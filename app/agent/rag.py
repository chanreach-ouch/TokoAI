from app.services.automation import AutomationBlocked, check as check_policy
from fastapi import HTTPException
from pydantic import ValidationError
from app.services.orders import Checkout, OrderError, create_order
import logging
from app.services.media import load_image_data
import httpx
from google import genai
from google.genai import types
from sqlalchemy import select

from app.core.db import AsyncSessionLocal
from app.models.product import Product
from app.models.shop import Shop
from app.models.seller import Seller
from app.models.customer import Customer
from app.models.faq import FAQ
from app.models.chat import Conversation, Message
from app.models.seller_persona import SellerPersonaProfile
from app.config import settings
from app.agent.prompts import get_system_prompt

if not settings.GEMINI_API_KEY.strip():
    # An empty key must not fall through to SDK ambient credentials/ADC.
    raise RuntimeError("GEMINI_API_KEY must be explicitly configured")
client = genai.Client(api_key=settings.GEMINI_API_KEY, http_options={"api_version": "v1beta"})

async def load_image_part(image_url=None, image_bytes=None, mime_type="image/jpeg", owner_id=None):
    try:
        loaded = await load_image_data(image_url, image_bytes, mime_type, owner_id)
        if loaded:
            data, mime = loaded
            return types.Part.from_bytes(data=data, mime_type=mime)
    except (ValueError, OSError, httpx.HTTPError):
        logging.getLogger(__name__).warning("Rejected unavailable or unsafe image media")
    return None

async def retrieve_relevant_products(query: str, session, shop_id, top_k=4):
    """
    Hybrid semantic & catalog retrieval bounded strictly by shop owner's seller_id.
    Uses text-embedding-004 with resilient catalog fallback.
    """
    try:
        shop_stmt = select(Shop).where(Shop.id == shop_id)
        shop_res = await session.execute(shop_stmt)
        shop = shop_res.scalar_one_or_none()
        
        if not shop:
            return []
            
        products = []
        try:
            response = await client.aio.models.embed_content(
                model="gemini-embedding-001",
                contents=query,
                config=types.EmbedContentConfig(output_dimensionality=768)
            )
            query_embedding = response.embeddings[0].values
            
            stmt = select(Product).where(
                Product.seller_id == shop.owner_id
            ).order_by(Product.embedding.cosine_distance(query_embedding)).limit(top_k)
            result = await session.execute(stmt)
            products = result.scalars().all()
        except Exception as embed_err:
            logging.getLogger(__name__).warning("Embedding retrieval unavailable: %s", type(embed_err).__name__)
            
        if not products:
            fallback_stmt = select(Product).where(
                Product.seller_id == shop.owner_id,
                Product.stock > 0
            ).order_by(Product.created_at.desc()).limit(top_k)
            fallback_res = await session.execute(fallback_stmt)
            products = fallback_res.scalars().all()
            
        return products
    except Exception as e:
        logging.getLogger(__name__).warning("Product retrieval failed: %s", type(e).__name__)
        return []

async def run_agent(
    sender_id: str, 
    shop_id, 
    message_text: str, 
    memory: list[str], 
    image_url: str | None = None, 
    image_bytes: bytes | None = None, 
    mime_type: str = "image/jpeg",
    action_id: str | None = None,
    policy_ticket=None,
    channel: str = "tiktok",
) -> str:
    if policy_ticket is not None:
        if (str(policy_ticket.shop_id), policy_ticket.buyer_id, policy_ticket.channel) != (str(shop_id), sender_id, channel):
            raise AutomationBlocked("Mismatched automation context")
        await check_policy(policy_ticket)
    async with AsyncSessionLocal() as session:
        # 1. Look up shop, seller, and persona profile
        shop_stmt = select(Shop).where(Shop.id == shop_id)
        shop_res = await session.execute(shop_stmt)
        shop = shop_res.scalar_one_or_none()
        
        seller = None
        persona_dict = None
        if shop:
            seller_res = await session.execute(select(Seller).where(Seller.id == shop.owner_id))
            seller = seller_res.scalar_one_or_none()
            
            persona_stmt = select(SellerPersonaProfile).where(SellerPersonaProfile.shop_id == shop.id)
            persona_res = await session.execute(persona_stmt)
            persona_profile = persona_res.scalar_one_or_none()
            if persona_profile:
                persona_dict = {
                    "selling_signature_summary": persona_profile.selling_signature_summary,
                    "opening_hooks": persona_profile.opening_hooks or [],
                    "persuasion_tactics": persona_profile.persuasion_tactics or [],
                    "avg_reply_length_chars": persona_profile.avg_reply_length_chars or 95
                }
            
        if not shop or not shop.is_active or not seller or not seller.is_active or not seller.ai_enabled:
            raise AutomationBlocked("Shop automation is unavailable")
        bot_tone = seller.bot_tone if (seller and seller.bot_tone) else "Friendly"
        shop_name = shop.name if (shop and shop.name) else "TokoAI Store"
        active_prompt = get_system_prompt(bot_tone=bot_tone, shop_name=shop_name, persona_profile=persona_dict)
        
        # 2. ZERO-AMNESIA: Conversation History Retrieval
        conv_rec = None
        if shop:
            conv_stmt = select(Conversation).where(
                Conversation.seller_id == shop.owner_id,
                Conversation.shop_id == shop.id, Conversation.channel == channel,
                Conversation.customer_platform_id == sender_id
            )
            conv_res = await session.execute(conv_stmt)
            conv_rec = conv_res.scalar_one_or_none()
            if (not memory or len(memory) < 2) and conv_rec:
                msg_stmt = select(Message).where(Message.conversation_id == conv_rec.id, Message.is_draft.is_(False), Message.delivery_status.in_(["received", "sent"])).order_by(Message.created_at.desc()).limit(8)
                msg_res = await session.execute(msg_stmt)
                db_msgs = msg_res.scalars().all()
                if db_msgs:
                    memory = [f"{'User' if m.role in ('user', 'customer') else 'Agent'}: {m.content}" for m in reversed(db_msgs)]

        # 3. LONG-TERM BUYER MEMORY & CRM RECOGNITION
        crm_text = ""
        customer_rec = None
        c_stmt = select(Customer).where(Customer.platform_id == sender_id, Customer.shop_id == shop_id, Customer.platform_source == channel)
        c_res = await session.execute(c_stmt)
        customer_rec = c_res.scalar_one_or_none()
        
        if customer_rec:
            tier = customer_rec.buyer_tier or ("VIP" if (customer_rec.total_orders or 0) >= 3 else ("RETURNING" if (customer_rec.total_orders or 0) > 0 else "NEW"))
            style_notes = customer_rec.communication_style_notes or "None"
            past_skus = ", ".join(customer_rec.last_purchased_skus or []) if customer_rec.last_purchased_skus else "None"
            pref_variants = customer_rec.preferred_sizes_variants or {}
            
            status_label = f"{tier} Regular Buyer (Greet warmly!)" if tier in ("RETURNING", "VIP") else "First-time Buyer"
            crm_text = (
                f"Customer CRM Profile:\n"
                f"- Name: {customer_rec.name or 'Customer'}\n"
                f"- Buyer Tier: {tier} ({status_label})\n"
                f"- Saved Phone: {customer_rec.phone or 'Not yet provided'}\n"
                f"- Saved Address: {customer_rec.shipping_address or 'Not yet provided'}\n"
                f"- Lifetime Orders: {customer_rec.total_orders or 0} (LTV: ${customer_rec.lifetime_value_usd or 0.0:.2f})\n"
                f"- Communication Habits: {style_notes}\n"
                f"- Past Purchased SKUs: {past_skus}\n"
                f"- Preferred Sizes/Variants: {pref_variants}\n\n"
            )
            
        # 4. Catalog Retrieval with Bargaining Price Range
        products = await retrieve_relevant_products(message_text, session, shop_id)
        
        context = "Relevant Products Catalog:\n"
        if not products:
            context += "- No matching catalog items found for this specific query.\n"
        for p in products:
            p_name = getattr(p, "name_kh", None) or getattr(p, "name", "Product")
            p_sku = getattr(p, "sku", None) or str(p.id)[:8]
            p_price = float(getattr(p, "price", getattr(p, "price_usd", 0.0)))
            p_khr = int(p_price * 4100)
            p_stock = int(getattr(p, "stock", getattr(p, "stock_qty", 0)))
            p_desc = getattr(p, "description", "") or ""
            
            # Cultural Bargaining Attributes
            min_bargain = float(getattr(p, "min_negotiation_price", p_price) or p_price)
            bargain_info = f" [Bargain Floor: ${min_bargain:.2f}]" if min_bargain < p_price else " [Firm Price]"
            
            p_vars = getattr(p, "variants", []) or []
            var_info = ""
            if p_vars and isinstance(p_vars, list):
                var_strs = []
                for v in p_vars:
                    if isinstance(v, dict):
                        sz = v.get("size", "")
                        col = v.get("color", "")
                        stk = v.get("stock", 0)
                        label = f"{sz} {col}".strip()
                        var_strs.append(f"{label}: {stk} in stock" if stk > 0 else f"{label}: Sold Out")
                if var_strs:
                    var_info = f" (Variants: {', '.join(var_strs)})"
                    
            context += f"- {p_name} (SKU: {p_sku}): ${p_price:.2f} ({p_khr:,} ៛){bargain_info} - {p_desc} (Total Stock: {p_stock}){var_info}\n"
            
        # 5. Store Custom FAQs
        faq_text = ""
        if shop:
            faq_stmt = select(FAQ).where(FAQ.seller_id == shop.owner_id).limit(6)
            faq_res = await session.execute(faq_stmt)
            faqs = faq_res.scalars().all()
            if faqs:
                faq_text = "\n\nStore Custom FAQs & Store Rules:\n" + "\n".join([f"- Q: {f.question}\n  A: {f.answer}" for f in faqs])

        # 6. Chronological turn history
        history = "\n".join(reversed(memory)) if memory else "None (first turn)"
        
        image_instruction = ""
        if image_url or image_bytes:
            image_instruction = (
                "\n[ATTACHED MEDIA NOTICE]: The customer attached an image.\n"
                "1. If this image is a Bank Transfer Slip / Receipt (ABA Mobile, Bakong, Wing, ACLEDA, Canadia):\n"
                "   - Read Bank Name, Amount, Currency, and Transaction Reference Code.\n"
                "   - Use 'confirm_payment_slip' only to acknowledge UNVERIFIED evidence. Never claim funds arrived.\n"
                "2. If this image is a Product / Clothing item:\n"
                "   - Compare visually against the Relevant Products Catalog and describe availability, price, and sizes.\n"
            )
            
        user_turn_prompt = (
            f"Shop ID: {shop_id}\n\n"
            f"{crm_text}"
            f"Context:\n{context}"
            f"{faq_text}\n"
            f"{image_instruction}\n"
            f"Recent Chat History:\n{history}\n\n"
            f"Customer Message: {message_text}\n"
            f"Provide your response in authentic spoken Khmer:"
        )
        
        # 7. Define Tools for Gemini 2.5 Flash
        agent_tools = types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name="create_order",
                    description="Creates a new order for the customer with atomic row-level inventory deduction. Supports Bakong KHQR, Cash on Delivery (COD), and variant selection.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "sku": types.Schema(type=types.Type.STRING, description="The exact product SKU from the catalog; names/fuzzy matches are not accepted"),
                            "quantity": types.Schema(type=types.Type.INTEGER, description="Quantity to purchase"),
                            "payment_method": types.Schema(type=types.Type.STRING, description="'KHQR' for QR scan or 'COD' for Cash on Delivery"),
                            "delivery_city": types.Schema(type=types.Type.STRING, description="'Phnom Penh', 'Province', or specific province name"),
                            "customer_phone": types.Schema(type=types.Type.STRING, description="Customer Cambodian phone number (e.g. 012345678)"),
                            "delivery_address": types.Schema(type=types.Type.STRING, description="Customer landmark delivery address"),
                            "size": types.Schema(type=types.Type.STRING, description="Product size if specified (e.g. S, M, L, XL)"),
                            "color": types.Schema(type=types.Type.STRING, description="Product color if specified (e.g. Black, White, Denim)"),
                            "variant_sku": types.Schema(type=types.Type.STRING, description="Exact sub-SKU to uniquely select a variant when needed"),
                            "expected_unit_price": types.Schema(type=types.Type.NUMBER, description="Catalog unit price only; discounts require merchant approval")
                        },
                        required=["sku", "quantity", "customer_phone", "delivery_address", "delivery_city"]
                    )
                ),
                types.FunctionDeclaration(
                    name="negotiate_price",
                    description="Records a buyer offer for an exact SKU. Does not authorize discounts; a validated merchant quote is required before checkout.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "sku": types.Schema(type=types.Type.STRING, description="Product SKU or name being negotiated"),
                            "buyer_offered_price": types.Schema(type=types.Type.NUMBER, description="The price offered by the buyer in USD")
                        },
                        required=["sku", "buyer_offered_price"]
                    )
                ),
                types.FunctionDeclaration(
                    name="confirm_payment_slip",
                    description="Acknowledges UNVERIFIED receipt evidence only. Does not verify, settle, mark paid, or authorize packing/shipping. The shop owner must independently confirm received funds.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "bank_name": types.Schema(type=types.Type.STRING, description="Name of bank (e.g. ABA Bank, Bakong, Wing, ACLEDA)"),
                            "amount": types.Schema(type=types.Type.NUMBER, description="The transfer amount detected on the slip"),
                            "currency": types.Schema(type=types.Type.STRING, description="Currency code: USD or KHR"),
                            "transaction_ref": types.Schema(type=types.Type.STRING, description="Transaction reference code from receipt")
                        },
                        required=["bank_name", "amount"]
                    )
                ),
                types.FunctionDeclaration(
                    name="escalate_to_human",
                    description="Escalates conversation to a human manager and pauses AI responses. Call when customer is angry, reports damaged/wrong items, or asks for bulk wholesale orders (10+ units).",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "reason": types.Schema(type=types.Type.STRING, description="Reason: CUSTOMER_COMPLAINT, WHOLESALE_LEAD, or CUSTOM_REQUEST")
                        },
                        required=["reason"]
                    )
                )
            ]
        )
        
        # Load multimodal image part if provided
        image_part = await load_image_part(image_url, image_bytes, mime_type, owner_id=shop.owner_id if shop else None)
        user_parts = []
        if image_part:
            user_parts.append(image_part)
        user_parts.append(types.Part.from_text(text=user_turn_prompt))
        
        try:
            if policy_ticket is not None:
                await check_policy(policy_ticket)
            # First turn generation with Gemini 2.5 Flash
            response = await client.aio.models.generate_content(
                model="gemini-2.5-flash",
                contents=[types.Content(role="user", parts=user_parts)],
                config=types.GenerateContentConfig(
                    system_instruction=active_prompt,
                    tools=[agent_tools] if policy_ticket is not None and policy_ticket.mode == "AUTOPILOT" else None
                )
            )
            
            # Check for function calls
            if response.function_calls:
                await check_policy(policy_ticket, tool=True)
                fc = response.function_calls[0]
                
                # --- CASE 1: Escalate to Human ---
                if fc.name == "escalate_to_human":
                    from app.services.automation import take_over
                    await take_over(policy_ticket, str(fc.args.get("reason", "CUSTOM_REQUEST")))
                    raise AutomationBlocked("Human takeover activated")

                # --- CASE 2: Cultural Bargaining Engine Tool ---
                elif fc.name == "negotiate_price":
                    from app.services.automation import record_bargain
                    negotiate_res = await record_bargain(policy_ticket, str(fc.args.get("sku", "")), fc.args.get("buyer_offered_price"))

                    part_result = types.Part.from_function_response(
                        name="negotiate_price",
                        response=negotiate_res
                    )
                    tool_content = types.Content(role="tool", parts=[part_result])
                    if policy_ticket is not None:
                        await check_policy(policy_ticket)
                    final_response = await client.aio.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[
                            types.Content(role="user", parts=user_parts),
                            response.candidates[0].content,
                            tool_content
                        ],
                        config=types.GenerateContentConfig(
                            system_instruction=active_prompt,
                            tools=[agent_tools] if policy_ticket is not None and policy_ticket.mode == "AUTOPILOT" else None
                        )
                    )
                    return (final_response.text or "").strip()

                # --- CASE 3: Receipt evidence is never financial verification ---
                elif fc.name == "confirm_payment_slip":
                    # The worker already stores inbound text/media as evidence. Do not
                    # let model arguments select an order, create a transaction, or
                    # establish payment. Return deterministic wording rather than
                    # another model turn that could hallucinate successful settlement.
                    return (
                        "អរគុណបង! បង្កាន់ដៃនេះមិនទាន់បានផ្ទៀងផ្ទាត់ការទូទាត់ទេ។ "
                        "សូមរង់ចាំម្ចាស់ហាងពិនិត្យការបង់ប្រាក់ជូនបង។"
                    )

                # Deterministic service owns validation, locking, idempotency and all effects.
                elif fc.name == "create_order":
                    try:
                        if not action_id:
                            raise OrderError("Simulation/direct calls cannot create orders without a trusted event ID")
                        request = Checkout.model_validate(dict(fc.args))
                        async with AsyncSessionLocal() as checkout_session:
                            created = await create_order(
                                checkout_session, shop_id=shop.id, buyer_platform_id=sender_id,
                                action_key=action_id, request=request, channel=channel, policy_ticket=policy_ticket,
                            )
                        tool_result = {
                            "status": "success", "order_id": str(created.id),
                            "order_status": created.status,
                            "total_usd": str(created.total_amount_usd),
                            "delivery_fee_usd": str(created.delivery_fee_usd),
                            "payment_method": created.payment_method,
                            "khqr_code": created.khqr_string,
                            "message_to_user": f"Order state: {created.status}. Only the payment ledger establishes manual settlement, never a receipt.",
                        }
                    except (OrderError, ValidationError, HTTPException) as exc:
                        tool_result = {"status": "failed", "reason": str(exc),
                                       "message_to_user": "Order was not created. Ask for valid SKU, variant, delivery details or merchant approval."}

                    if tool_result["status"] == "failed":
                        return (
                            "សូមពិនិត្យព័ត៌មានទំនិញ និងការដឹកជញ្ជូន ឬទាក់ទងម្ចាស់ហាងសិនណា៎បង។ "
                            "អូនមិនទាន់អាចបង្កើតការកម្ម៉ង់នេះបានទេ។"
                        )

                    part_result = types.Part.from_function_response(
                        name="create_order",
                        response=tool_result
                    )
                    tool_content = types.Content(role="tool", parts=[part_result])
                    if policy_ticket is not None:
                        await check_policy(policy_ticket)
                    final_response = await client.aio.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[
                            types.Content(role="user", parts=user_parts),
                            response.candidates[0].content,
                            tool_content
                        ],
                        config=types.GenerateContentConfig(
                            system_instruction=active_prompt,
                            tools=[agent_tools] if policy_ticket is not None and policy_ticket.mode == "AUTOPILOT" else None
                        )
                    )
                    return (final_response.text or "").strip() or tool_result.get("message_to_user", "អរគុណច្រើនបង! អូនបានកត់ត្រាការកម្ម៉ង់ជូនបងរួចរាល់ហើយណា៎បង!")
                    
            return response.text
        except AutomationBlocked:
            raise
        except Exception as e:
            logging.getLogger(__name__).warning("Gemini generation failed: %s", type(e).__name__)
            return "សួស្តីបង! អរគុណសម្រាប់ការទាក់ទងមក TokoAI។ តើបងត្រូវការឱ្យខ្ញុំជួយពិនិត្យមើលម៉ូដ ឬតម្លៃទំនិញណាមួយដែរទេបង?"

async def generate_agent_reply(message_text: str, session=None, shop_id=None, sender_id: str = "sim-customer", conversation_history: list = None, image_url: str | None = None) -> str:
    memory = conversation_history or []
    return await run_agent(sender_id, shop_id, message_text, memory, image_url=image_url)
