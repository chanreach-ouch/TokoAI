import asyncio
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from google import genai
from google.genai import types

from app.core.db import get_db
from app.core.auth import get_current_shop_owner
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/consultant", tags=["AI Business Consultant"])
client = genai.Client(api_key=settings.GEMINI_API_KEY, http_options={"api_version": "v1beta"})

class ConsultantChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: Optional[List[dict]] = None


def _build_history_contents(history: Optional[List[dict]]) -> list[types.Content]:
    if not history:
        return []
    contents: list[types.Content] = []
    for item in history[-6:]:
        if not isinstance(item, dict):
            continue
        raw_role = str(item.get("role") or "").strip().lower()
        role = "user" if raw_role == "user" else "model" if raw_role in {"model", "advisor", "assistant"} else ""
        text = str(item.get("content") or item.get("text") or "").strip()[:1000]
        if role and text:
            contents.append(types.Content(role=role, parts=[types.Part.from_text(text=text)]))
    return contents

@router.post("/chat", summary="Chat with TokoAI Merchant Business Consultant")
async def chat_consultant(
    payload: ConsultantChatRequest,
    seller_id: str = Depends(get_current_shop_owner),
    db: AsyncSession = Depends(get_db)
):
    from app.core.tenancy import authorized_shop
    from app.services.merchant_reporting import business_intelligence
    shop = await authorized_shop(db, seller_id, owner_only=True)
    shop_name = shop.name

    # Define deterministic tools for Gemini to query tenant database
    consultant_tools = types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_top_selling_skus",
                description="Fetches the best-selling products by quantity and revenue over the last 30 days.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "limit": types.Schema(type=types.Type.INTEGER, description="Number of top items to return (default 5)")
                    }
                )
            ),
            types.FunctionDeclaration(
                name="get_low_stock_predictions",
                description="Identifies items that will run out of stock in under 5 days based on recent sales velocity.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={}
                )
            ),
            types.FunctionDeclaration(
                name="get_revenue_and_profit_summary",
                description="Returns total gross revenue, COGS, gross profit, and profit margin %.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={}
                )
            ),
            types.FunctionDeclaration(
                name="get_drop_off_reasons",
                description="Analyzes abandoned carts, pending unpaid orders, and bargaining exits.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={}
                )
            )
        ]
    )

    system_instruction = f"""You are the Lead Executive Business & E-Commerce Advisor for '{shop_name}' on TokoAI Cambodia.
You provide sharp, data-backed insights on inventory restocks, pricing, product margins, and customer conversion.
- ALWAYS use your tools when asked about sales numbers, stockouts, margins, or customer drop-offs.
- Speak professionally and concisely. Support both English and Spoken Khmer as requested by the merchant.
- Label forecasts as estimates. Null costs, margins or drop-off causes are unknown; never invent them. Receipts are owner attestations, not bank verification.
"""

    message_text = payload.message.strip()
    if not message_text:
        raise HTTPException(422, "Message cannot be blank")

    user_parts = [types.Part.from_text(text=message_text)]
    prior_contents = _build_history_contents(payload.history)
    turn_contents = [*prior_contents, types.Content(role="user", parts=user_parts)]

    try:
        async with asyncio.timeout(20):
            response = await client.aio.models.generate_content(
                model="gemini-2.5-flash",
                contents=turn_contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=[consultant_tools]
                )
            )

        if response.function_calls:
            fc = response.function_calls[0]
            tool_data = {}

            report = await business_intelligence(db, shop)
            if fc.name == "get_top_selling_skus":
                limit = (fc.args or {}).get("limit", 5)
                if type(limit) is not int or not 1 <= limit <= 20:
                    raise HTTPException(422, "Limit must be an integer from 1 to 20")
                tool_data = {"top_products": sorted(report["products_forecast"],
                    key=lambda p: p["units_sold_30d"], reverse=True)[:limit], "notice": report["notice"]}
            elif fc.name == "get_low_stock_predictions":
                tool_data = {"critical_items": [p for p in report["products_forecast"]
                    if p["stock_status"] in {"OUT_OF_STOCK", "CRITICAL_RESTOCK"}], "notice": report["notice"]}
            elif fc.name == "get_revenue_and_profit_summary":
                tool_data = {**report["pnl_summary"], "notice": report["notice"]}
            elif fc.name == "get_drop_off_reasons":
                tool_data = {**report["drop_off_metrics"], "notice": "Drop-off causes are unknown; pending orders do not prove abandonment."}
            else:
                raise HTTPException(422, "Unsupported reporting action")

            # Return tool response to Gemini for final strategic coaching
            part_result = types.Part.from_function_response(
                name=fc.name,
                response=tool_data
            )
            async with asyncio.timeout(20):
                final_response = await client.aio.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[
                        *turn_contents,
                        response.candidates[0].content,
                        types.Content(role="tool", parts=[part_result])
                    ],
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        tools=[consultant_tools]
                    )
                )
            return {"reply": (final_response.text or "").strip(), "tool_called": fc.name, "data": tool_data}

        return {"reply": (response.text or "").strip(), "tool_called": None, "data": None}

    except HTTPException:
        raise
    except Exception:
        logger.warning("Consultant report request failed")
        if not (settings.GEMINI_API_KEY or "").strip():
            raise HTTPException(
                503,
                "AI Business Consultant requires a configured Gemini API key. Your KPI and stock planning table above remains live.",
            )
        raise HTTPException(503, "Consultant unavailable. Retry later; no analysis was completed.")
