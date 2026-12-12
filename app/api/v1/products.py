import asyncio
from fastapi.responses import Response
from app.core.tenancy import authorized_shop, lock_operating_shop
from app.services import ai_budget
from app.services.media import MAX_IMAGE_BYTES, MediaError, read_image, store_image
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, or_, select
from typing import Optional
from app.core.db import get_db
from app.core.auth import get_current_seller, get_current_shop_owner
from app.core.auth import verify_token
from app.models.product import Product
from app.services.gemini import extract_vision_data, embed_text
from pydantic import BaseModel, Field, ValidationError, ConfigDict, field_validator
from decimal import Decimal
import uuid
import json

router = APIRouter(prefix="/products", tags=["Products"])


class CatalogAmounts(BaseModel):
    price: Decimal = Field(gt=0, decimal_places=2, max_digits=10, allow_inf_nan=False)
    stock: int = Field(default=0, strict=True, ge=0, le=2147483647)


@router.post("/extract-vision")
async def extract_vision(
    file: UploadFile = File(...),
    seller_id: str = Depends(get_current_shop_owner),
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
):
    shop = await authorized_shop(db, seller_id, owner_only=True)
    data = await file.read(MAX_IMAGE_BYTES + 1)
    await file.close()
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "Image exceeds the 5 MiB limit")
    try:
        asset_id, clean, mime = await asyncio.to_thread(
            store_image,
            shop.owner_id,
            data,
            file.content_type or "",
            file.filename,
        )
    except (MediaError, FileExistsError) as exc:
        raise HTTPException(422, "Invalid or unsafe image upload") from exc
    try:
        budget = await ai_budget.reserve(db, seller_id, payload.get("ver", 0))
        await ai_budget.check(db, budget)
        await db.commit()  # No policy locks are held during a model request.
        extracted = await extract_vision_data(clean, mime)
        await ai_budget.check(db, budget)
    except ValueError:
        raise HTTPException(
            503, "Vision extraction unavailable; no product facts confirmed"
        ) from None
    extracted["image_url"] = f"/api/v1/products/images/{asset_id}"
    return extracted


@router.get("/images/{asset_id}")
async def product_image(
    asset_id: uuid.UUID,
    seller_id: str = Depends(get_current_seller),
    db: AsyncSession = Depends(get_db),
):
    shop = await authorized_shop(db, seller_id)
    try:
        data, mime = await asyncio.to_thread(read_image, shop.owner_id, asset_id)
    except (FileNotFoundError, MediaError) as exc:
        raise HTTPException(404, "Image not found") from exc
    return Response(
        data,
        media_type=mime,
        headers={
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.post("")
@router.post("/")
async def create_product(
    request: Request,
    seller_id: str = Depends(get_current_shop_owner),
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
):
    """
    Saves the product to the DB with bargaining ranges & predictive COGS.
    Generates a 768d vector embedding for RAG.
    """
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        data = await request.json()
    else:
        form = await request.form()
        data = dict(form)

    name = data.get("name")
    if not name:
        raise HTTPException(status_code=422, detail="Product name is required")

    try:
        amounts = CatalogAmounts.model_validate(
            {
                "price": data.get("price"),
                "stock": data.get("stock", 0)
                if "application/json" in content_type
                else int(data.get("stock", 0)),
            }
        )
    except (ValidationError, ValueError, TypeError):
        raise HTTPException(
            422,
            "A positive two-decimal USD price and whole nonnegative stock are required",
        ) from None
    price = float(amounts.price)
    stock = amounts.stock
    category = data.get("category")
    description = data.get("description")
    image_url = data.get("image_url")
    sku = data.get("sku") or f"SKU-{str(uuid.uuid4().hex[:6]).upper()}"
    name_kh = data.get("name_kh")

    # Cultural Bargaining & Predictive Inventory Attributes
    min_negotiation_price = float(data.get("min_negotiation_price", price) or price)
    allow_free_delivery = bool(data.get("allow_free_delivery_negotiation", True))
    negotiation_step = float(data.get("negotiation_step_usd", 0.50) or 0.50)
    # Missing cost is unknown (legacy schema uses zero), never an invented 55%.
    cost_price = (
        float(data["cost_price_usd"]) if data.get("cost_price_usd") is not None else 0.0
    )
    reorder_threshold = int(data.get("reorder_threshold", 10) or 10)

    # Process variants (Sizes, Colors, Stock)
    variants = data.get("variants") or []
    if isinstance(variants, str):
        try:
            variants = json.loads(variants)
        except Exception:
            variants = []

    if variants and isinstance(variants, list):
        variant_total_stock = sum(
            int(v.get("stock", 0)) for v in variants if isinstance(v, dict)
        )
        if variant_total_stock > 0 and stock == 0:
            stock = variant_total_stock

    # 1. Generate text for embedding (including variant sizes & colors)
    variant_text = ""
    if variants:
        variant_text = f" Available Variants: {', '.join([f'{v.get("size", "")} {v.get("color", "")}'.strip() for v in variants if isinstance(v, dict)])}"
    product_text = f"Product Name: {name}. Khmer Name: {name_kh or ''}. SKU: {sku}. Category: {category}. Price: ${price}. Description: {description}.{variant_text}"

    # 2. Get vector from Gemini
    budget = await ai_budget.reserve(
        db, seller_id, payload.get("ver", 0), optional=True
    )
    embedding = None
    if budget is not None:
        await ai_budget.check(db, budget)
        await db.commit()
        embedding = await embed_text(product_text)
        await ai_budget.check(db, budget)

    # Preserve the existing scoped duplicate warning without poisoning the
    # transaction if an optional vector comparison is unavailable.
    await lock_operating_shop(
        db, seller_id, owner_only=True, token_version=payload.get("ver", 0)
    )
    if embedding is not None:
        try:
            distance = Product.embedding.cosine_distance(embedding)
            async with db.begin_nested():
                result = await db.execute(
                    select(Product.name, (1 - distance).label("similarity"))
                    .where(
                        Product.seller_id == uuid.UUID(seller_id),
                        Product.embedding.is_not(None),
                    )
                    .order_by(distance)
                    .limit(1)
                )
                top_match = result.one_or_none()
            if top_match and top_match.similarity and top_match.similarity > 0.98:
                raise HTTPException(
                    409,
                    "A possible matching catalog item needs owner review before creating another product",
                )
        except HTTPException:
            raise
        except Exception:
            pass

    # 4. Save to DB
    new_product = Product(
        id=uuid.uuid4(),
        seller_id=uuid.UUID(seller_id),
        name=name,
        name_kh=name_kh,
        sku=sku,
        category=category,
        description=description,
        price=price,
        stock=stock,
        variants=variants,
        image_url=image_url,
        min_negotiation_price=min_negotiation_price,
        allow_free_delivery_negotiation=allow_free_delivery,
        negotiation_step_usd=negotiation_step,
        cost_price_usd=cost_price,
        reorder_threshold=reorder_threshold,
        embedding=embedding,
    )

    db.add(new_product)
    await db.commit()
    await db.refresh(new_product)

    return {
        "message": "Product saved successfully",
        "id": str(new_product.id),
        "sku": new_product.sku,
        "name": new_product.name,
        "price": new_product.price,
        "min_negotiation_price": new_product.min_negotiation_price,
        "variants_count": len(variants),
    }


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@router.get("")
@router.get("/")
async def get_products(
    response: Response,
    seller_id: str = Depends(get_current_shop_owner),
    db: AsyncSession = Depends(get_db),
    limit: int | None = Query(default=None, ge=1, le=500),
    offset: int = Query(default=0, ge=0, le=100000),
    q: str | None = Query(default=None, max_length=200),
):
    """
    Fetches tenant-scoped products for the dashboard UI with optional
    server-side search and bounded pagination.
    """
    conditions = [Product.seller_id == uuid.UUID(seller_id)]
    search_term = q.strip() if q else ""
    if search_term:
        pattern = f"%{_escape_like(search_term)}%"
        conditions.append(
            or_(
                Product.name.ilike(pattern, escape="\\"),
                Product.name_kh.ilike(pattern, escape="\\"),
                Product.sku.ilike(pattern, escape="\\"),
                Product.category.ilike(pattern, escape="\\"),
            )
        )

    statement = (
        select(Product)
        .where(*conditions)
        .order_by(Product.created_at.desc(), Product.id.desc())
        .offset(offset)
    )
    if limit is not None:
        statement = statement.limit(limit)
    result = await db.execute(statement)
    products = result.scalars().all()

    if limit is not None or offset > 0:
        count_result = await db.execute(
            select(func.count(Product.id)).where(*conditions)
        )
        total = int(count_result.scalar_one() or 0)
    else:
        total = len(products)
    response.headers["X-Total-Count"] = str(total)
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "name_kh": p.name_kh or p.name,
            "sku": p.sku or str(p.id)[:8],
            "price": float(p.price),
            "stock": int(p.stock),
            "variants": p.variants or [],
            "category": p.category,
            "description": p.description,
            "image_url": p.image_url,
            "min_negotiation_price": float(p.min_negotiation_price or p.price),
            "allow_free_delivery_negotiation": bool(p.allow_free_delivery_negotiation),
            "negotiation_step_usd": float(p.negotiation_step_usd or 0.50),
            "cost_price_usd": float(p.cost_price_usd or 0.0),
            "reorder_threshold": int(p.reorder_threshold or 10),
        }
        for p in products
    ]


class ProductUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    stock: int | None = Field(default=None, strict=True, ge=0, le=2147483647)
    expected_stock: int | None = Field(default=None, strict=True, ge=0, le=2147483647)
    price: Decimal | None = Field(
        default=None, gt=0, decimal_places=2, max_digits=10, allow_inf_nan=False
    )
    name: str | None = Field(default=None, min_length=1, max_length=200)
    variants: Optional[list] = None
    min_negotiation_price: Decimal | None = Field(
        default=None, ge=0, decimal_places=2, max_digits=10, allow_inf_nan=False
    )
    allow_free_delivery_negotiation: bool | None = Field(default=None, strict=True)
    negotiation_step_usd: Decimal | None = Field(
        default=None, gt=0, decimal_places=2, max_digits=10, allow_inf_nan=False
    )
    cost_price_usd: Decimal | None = Field(
        default=None, ge=0, decimal_places=2, max_digits=10, allow_inf_nan=False
    )
    reorder_threshold: int | None = Field(
        default=None, strict=True, ge=0, le=2147483647
    )

    @field_validator("variants")
    @classmethod
    def valid_variants(cls, value):
        from app.services.orders import variant_identity, OrderError

        if value is None:
            return value
        if len(value) > 200:
            raise ValueError("Too many variants")
        identities = []
        for row in value:
            if (
                not isinstance(row, dict)
                or type(row.get("stock")) is not int
                or not 0 <= row["stock"] <= 2147483647
            ):
                raise ValueError("Each variant needs whole nonnegative stock")
            try:
                identity = variant_identity(row)
            except OrderError:
                raise ValueError("Invalid variant identity") from None
            if not identity:
                raise ValueError("An exact variant identity is required")
            identities.append(json.dumps(identity, sort_keys=True))
        if len(set(identities)) != len(identities):
            raise ValueError("Duplicate variant identities")
        if sum(row["stock"] for row in value) > 2147483647:
            raise ValueError("Variant stock exceeds supported limit")
        return value


@router.patch("/{product_id}")
async def update_product(
    product_id: str,
    req: ProductUpdate,
    seller_id: str = Depends(get_current_shop_owner),
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token),
):
    await lock_operating_shop(
        db, seller_id, owner_only=True, token_version=payload.get("ver", 0)
    )
    try:
        identity = uuid.UUID(product_id)
    except ValueError:
        raise HTTPException(404, "Product not found") from None
    stmt = (
        select(Product)
        .where(Product.id == identity, Product.seller_id == uuid.UUID(seller_id))
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    result = await db.execute(stmt)
    prod = result.scalar_one_or_none()
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found")
    if req.expected_stock is not None and req.expected_stock != prod.stock:
        raise HTTPException(409, "Inventory changed; refresh before updating")

    if req.variants is not None:
        if req.stock is not None and req.stock != sum(v["stock"] for v in req.variants):
            raise HTTPException(422, "Stock must match the reviewed variant totals")
        prod.variants = req.variants
        total_var_stock = sum(
            int(v.get("stock", 0)) for v in req.variants if isinstance(v, dict)
        )
        if total_var_stock >= 0:
            prod.stock = total_var_stock
    elif req.stock is not None:
        if prod.variants:
            if len(prod.variants) != 1 or not isinstance(prod.variants[0], dict):
                raise HTTPException(
                    409, "Update exact variant counts for a multi-variant product"
                )
            prod.variants = [{**prod.variants[0], "stock": req.stock}]
        prod.stock = req.stock

    if req.price is not None:
        prod.price = req.price
    if req.name is not None:
        prod.name = req.name
    if req.min_negotiation_price is not None:
        prod.min_negotiation_price = req.min_negotiation_price
    if req.allow_free_delivery_negotiation is not None:
        prod.allow_free_delivery_negotiation = req.allow_free_delivery_negotiation
    if req.negotiation_step_usd is not None:
        prod.negotiation_step_usd = req.negotiation_step_usd
    if req.cost_price_usd is not None:
        prod.cost_price_usd = req.cost_price_usd
    if req.reorder_threshold is not None:
        prod.reorder_threshold = req.reorder_threshold

    await db.commit()
    return {
        "status": "success",
        "id": str(prod.id),
        "stock": prod.stock,
        "price": prod.price,
        "min_negotiation_price": prod.min_negotiation_price,
        "variants": prod.variants or [],
    }


@router.delete("/{product_id}")
async def delete_product(
    product_id: str,
    seller_id: str = Depends(get_current_shop_owner),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Product).where(
        Product.id == uuid.UUID(product_id), Product.seller_id == uuid.UUID(seller_id)
    )
    result = await db.execute(stmt)
    prod = result.scalar_one_or_none()
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found")

    await db.delete(prod)
    await db.commit()
    return {"status": "success", "message": "Product deleted successfully"}
