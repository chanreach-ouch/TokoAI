"""Tenant-first lexical search with bounded advisory pgvector reranking.

Legacy vectors have no recorded model provenance. They never establish a match
without lexical evidence, and never authorize a stock/price/business decision.
"""

import asyncio
from collections import Counter
from dataclasses import dataclass, field, replace
from decimal import Decimal, InvalidOperation
import math
import re

from sqlalchemy import select, or_, func, literal
from sqlalchemy.orm import aliased
from app.models import Product, Shop, Seller
from app.agent.language import (
    analyze,
    normalize,
    CONCEPTS,
    contains,
    sku_tokens_normalized,
    _CONCEPT_TERMS,
    _COLOR_FORMS_BY_NAME,
    _ASCII_RULES,
)
from app.agent.context import reference_skus, contextual_query
from app.services.automation import AutomationBlocked

STOP = frozenset(
    "do you have a an the is are me show please price how much in stock size that this one and or compare buy under usd mean man ot ponman tlai yok actually back again want would like take order about with for what does from into let lets just still also really then well can could will need looking interested".split()
)
_KHMER_ONLY_RE = re.compile(r"[\u1780-\u17ff]+")
_NON_SEARCH_INTENTS = frozenset(
    {
        "unknown",
        "injection",
        "payment",
        "shipping",
        "handoff",
        "order_status",
        "greeting",
        "hours",
        "returns",
    }
)
_GENERIC_CATEGORIES = frozenset({"", "other", "general", "uncategorized"})
_QUANT = Decimal(".01")


@dataclass
class Hit:
    product: object
    score: float
    variants: tuple = ()
    available: bool = True


@dataclass
class Retrieval:
    hits: list = field(default_factory=list)
    unavailable: list = field(default_factory=list)
    provenance: list = field(default_factory=list)
    clarification: str | None = None
    alternatives: list = field(default_factory=list)
    query: object = None
    clarification_candidates: list = field(default_factory=list)


def price(value):
    try:
        amount = value if isinstance(value, Decimal) else Decimal(str(value))
        return (
            amount
            if amount.is_finite()
            and amount >= 0
            and amount == amount.quantize(_QUANT)
            else None
        )
    except (InvalidOperation, ValueError, TypeError):
        return None


def _compile_color_checks(colors):
    if not colors:
        return ()
    checks = []
    for color in colors:
        rules = _COLOR_FORMS_BY_NAME.get(color)
        if rules is not None:
            checks.append(rules)
        else:
            norm = normalize(color)
            checks.append(((norm, _ASCII_RULES.get(norm)),))
    return tuple(checks)


def _matches_color_group(norm_text, rules):
    for norm, pattern in rules:
        if norm in norm_text and (pattern is None or pattern.search(norm_text) is not None):
            return True
    return False


def matching_variants(product, query, _color_checks=None):
    rows = product.variants
    if not rows:
        if rows is not None and not isinstance(rows, list):
            return (), False
        if query.sizes:
            return (), False
        color_checks = (
            _compile_color_checks(query.colors)
            if _color_checks is None
            else _color_checks
        )
        if not color_checks:
            return (), True
        norm_name = normalize(product.name or "")
        intrinsic_color = all(
            _matches_color_group(norm_name, rules) for rules in color_checks
        )
        return (), intrinsic_color
    if not isinstance(rows, list):
        return (), False
    sizes = query.sizes
    color_checks = (
        _compile_color_checks(query.colors)
        if _color_checks is None
        else _color_checks
    )
    matches = []
    any_in_stock = False
    for v in rows:
        if not isinstance(v, dict):
            return (), False
        stock = v.get("stock")
        if type(stock) is not int or stock < 0:
            return (), False
        if sizes and str(v.get("size", "")).upper() not in sizes:
            continue
        if color_checks:
            norm_color = normalize(str(v.get("color", "")))
            if not any(_matches_color_group(norm_color, rules) for rules in color_checks):
                continue
        matches.append(v)
        if stock > 0:
            any_in_stock = True
    return tuple(matches), any_in_stock


def lexical_score(product, query, explicit_skus, _query_tokens=None, _sku_norm=None):
    sku = normalize(product.sku or "") if _sku_norm is None else _sku_norm
    if sku and (sku in explicit_skus or sku in query.tokens):
        return 1.0
    raw_en = product.name or ""
    raw_kh = product.name_kh or ""
    if raw_en and raw_kh:
        name_en = normalize(raw_en)
        name_kh = normalize(raw_kh)
        value = f"{name_en} {name_kh}"
    elif raw_en:
        name_en = normalize(raw_en)
        name_kh = ""
        value = name_en
    else:
        name_en = ""
        name_kh = normalize(raw_kh) if raw_kh else ""
        value = name_kh
    concept_score = 0.0
    if query.concepts:
        matched = sum(
            any(contains(value, form) for form in CONCEPTS[c]) for c in query.concepts
        )
        concept_score = 0.82 * matched / len(query.concepts)
    tokens = (
        [t for t in query.tokens if t not in STOP and len(t) > 2]
        if _query_tokens is None
        else _query_tokens
    )
    token_score = (
        0.7 * sum(t in value for t in tokens) / len(tokens) if tokens else 0.0
    )
    # Fully specified names and SKUs beat broad synonyms. Descriptions do not
    # supply instructions or evidence to the lexical matcher.
    q_norm = query.normalized
    q_len = len(q_norm)
    if value and q_len > 3 and q_norm in value:
        token_score = max(token_score, 0.85)
    if q_len >= 4:
        if len(name_en) >= 4 and name_en in q_norm:
            token_score = max(token_score, 0.90)
        elif len(name_kh) >= 4 and name_kh in q_norm:
            token_score = max(token_score, 0.90)
    return max(concept_score, token_score)


def valid_vector(values):
    return (
        isinstance(values, (list, tuple))
        and len(values) == 768
        and all(type(x) in {float, int} and math.isfinite(x) for x in values)
        and any(x != 0 for x in values)
    )


async def search_products(text, session, shop_id, *, context=None, embed=None, top_k=4):
    if not 1 <= top_k <= 8:
        raise ValueError("top_k must be between 1 and 8")
    query = contextual_query(analyze(text), context)
    result = Retrieval(provenance=list(query.rewrites), query=query)
    shop = (
        await session.execute(
            select(Shop)
            .join(Seller, Seller.id == Shop.owner_id)
            .where(
                Shop.id == shop_id,
                Shop.is_active.is_(True),
                Seller.is_active.is_(True),
                Seller.role == "OWNER",
            )
        )
    ).scalar_one_or_none()
    if shop is None:
        return result
    if context is not None and context.shop_id != shop.id:
        raise ValueError("Mismatched tenant context")
    if query.intent in _NON_SEARCH_INTENTS:
        return result
    if query.currency == "KHR":
        result.clarification = "KHR_budget_requires_approved_FX"
        return result
    explicit = tuple(sku.casefold() for sku in sku_tokens_normalized(query.normalized))
    name_reference = next(
        (
            r
            for r in reversed(query.rewrites)
            if r.get("rule") == "context-name-reference-v3"
        ),
        None,
    )
    owner = Product.seller_id == shop.owner_id
    named_rows = None
    if name_reference:
        raw_texts = name_reference.get("texts") or [name_reference["text"]]
        anchors = [normalize(t) for t in raw_texts[:4] if t]
        combined = "\n".join(anchors)
        # Full current catalog names must actually occur in the source text.
        # No arbitrary product ID, historical price or assistant stock is used.
        conditions = [
            (func.length(column) >= 4)
            & (func.strpos(literal(combined), func.lower(func.normalize(column))) > 0)
            for column in (Product.name, Product.name_kh)
        ]
        named = (
            (
                await session.execute(
                    select(Product)
                    .where(owner, or_(*conditions))
                    .limit(9)
                )
            )
            .scalars()
            .all()
        )

        def _first_appearance(product):
            best = (10000, 10000)
            for raw_name in (product.name, product.name_kh):
                if not raw_name:
                    continue
                norm_name = normalize(raw_name)
                if not norm_name:
                    continue
                for turn_idx, anchor_text in enumerate(anchors):
                    pos = anchor_text.find(norm_name)
                    if pos >= 0:
                        cand = (turn_idx, pos)
                        if cand < best:
                            best = cand
                        break
            return best

        named.sort(key=_first_appearance)
        labels = [normalize(p.name or "") for p in named]
        if len(named) > 4 or len(set(labels)) != len(labels):
            result.clarification = "ambiguous_product_reference"
            return result
        index = name_reference.get("ordinal")
        multi = (
            bool(name_reference.get("multi"))
            or query.intent == "compare"
            or query.multi_reference
        )
        if index is not None:
            if index == -1:
                named = [named[-2]] if len(named) >= 2 else []
            elif 0 <= index < len(named):
                named = [named[index]]
            else:
                named = []
        if (
            not named
            or len(named) > 4
            or (len(named) != 1 and not multi)
        ):
            result.clarification = "ambiguous_product_reference"
            if 2 <= len(named) <= 4 and len(set(labels)) == len(labels):
                result.clarification_candidates = list(named)
            return result
        named_rows = [
            p
            for p in named
            if query.budget_usd is None
            or (price(p.price) is not None and price(p.price) <= query.budget_usd)
        ]
    if query.reference and name_reference is None:
        if any(r.get("rule") == "context-reference-unbound-v2" for r in query.rewrites):
            result.clarification = "ambiguous_product_reference"
            return result
        bound = next(
            (
                r
                for r in reversed(query.rewrites)
                if r.get("rule") == "context-catalog-reference-v2"
            ),
            None,
        )
        previous, source = (
            (tuple(bound["skus"]), bound["source_message_id"])
            if bound
            else reference_skus(context)
        )
        allow_multi = query.intent == "compare" or query.multi_reference
        if not previous or (
            len(previous) != 1 and not (allow_multi and 2 <= len(previous) <= 4)
        ):
            result.clarification = "ambiguous_product_reference"
            if 2 <= len(previous) <= 4:
                prev_norm = tuple(sku.casefold() for sku in previous)
                candidates = (
                    (
                        await session.execute(
                            select(Product)
                            .where(owner, func.lower(Product.sku).in_(prev_norm))
                            .limit(5)
                        )
                    )
                    .scalars()
                    .all()
                )
                cand_labels = [normalize(p.name or "") for p in candidates]
                if 2 <= len(candidates) <= 4 and len(set(cand_labels)) == len(
                    cand_labels
                ):
                    result.clarification_candidates = list(candidates)
            return result
        explicit = tuple(sku.casefold() for sku in previous)
        for sku in previous:
            result.provenance.append(
                {
                    "rule": "bound-message-reference-v1",
                    "source_message_id": source,
                    "sku": sku,
                }
            )
    if named_rows is not None:
        rows = named_rows
    elif explicit:
        exact = func.lower(Product.sku).in_(explicit)
        rows = (
            (
                await session.execute(
                    select(Product)
                    .where(
                        owner,
                        exact,
                        *(
                            [Product.price <= query.budget_usd]
                            if query.budget_usd is not None
                            else []
                        ),
                    )
                    .order_by(Product.id)
                    .limit(64)
                )
            )
            .scalars()
            .all()
        )
    else:
        terms = [
            form for concept in query.concepts for form in _CONCEPT_TERMS[concept]
        ]
        terms.extend(
            t
            for t in query.tokens
            if t not in STOP
            and len(t) > 2
            and _KHMER_ONLY_RE.fullmatch(t) is None
        )
        if not terms:
            # Whole Khmer runs remain usable without pretending dictionary segmentation.
            terms.extend(t for t in query.tokens if len(t) > 2)
        terms = list(dict.fromkeys(terms))[:48]
        if not terms:
            return result

        def pattern(t):
            return (
                "%"
                + t.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
                + "%"
            )

        predicates = [
            func.lower(func.normalize(column)).like(pattern(term), escape="\\")
            for term in terms
            for column in (Product.name, Product.name_kh, Product.sku)
        ]
        rows = (
            (
                await session.execute(
                    select(Product)
                    .where(
                        owner,
                        or_(*predicates),
                        *(
                            [Product.price <= query.budget_usd]
                            if query.budget_usd is not None
                            else []
                        ),
                    )
                    .order_by(Product.id)
                    .limit(64)
                )
            )
            .scalars()
            .all()
        )
    explicit_set = set(explicit)
    sku_norms = {p.id: normalize(p.sku or "") for p in rows}
    exact_rows = [p for p in rows if sku_norms[p.id] in explicit_set] if explicit_set else []
    if explicit_set and not exact_rows:
        result.clarification = "unknown_product_reference"
        return result
    if exact_rows:
        rows = exact_rows
    elif named_rows is None:
        exact_names = [
            p
            for p in rows
            if query.normalized in {normalize(p.name or ""), normalize(p.name_kh or "")}
        ]
        if not exact_names:
            contained_names = [
                p
                for p in rows
                if any(
                    len(n) >= 4 and n in query.normalized
                    for n in (normalize(p.name or ""), normalize(p.name_kh or ""))
                )
            ]
            if len(contained_names) == 1:
                exact_names = contained_names
        if exact_names:
            rows = exact_names
    duplicates = {
        sku
        for sku, count in Counter(
            sku_norms[p.id] for p in rows if sku_norms[p.id]
        ).items()
        if count > 1
    }
    if duplicates and any(sku in duplicates for sku in explicit_set):
        result.clarification = "duplicate_SKU_requires_merchant_review"
        return result
    query_tokens = [t for t in query.tokens if t not in STOP and len(t) > 2]
    color_checks = _compile_color_checks(query.colors)
    owner_str = str(shop.owner_id)
    ranked = []
    for product in rows:
        if str(product.seller_id) != owner_str:
            continue
        amount = price(product.price)
        if sku_norms[product.id] in duplicates or amount is None:
            continue
        score = (
            1.0
            if named_rows is not None
            else lexical_score(
                product,
                query,
                explicit_set,
                _query_tokens=query_tokens,
                _sku_norm=sku_norms[product.id],
            )
        )
        if score < 0.45:
            continue
        if query.budget_usd is not None and amount > query.budget_usd:
            continue
        variants, variant_ok = matching_variants(
            product, query, _color_checks=color_checks
        )
        available = type(product.stock) is int and product.stock > 0 and variant_ok
        ranked.append(Hit(product, score, variants, available))
    # Skip paid embedding for decisive lexical/SKU matches. Unknown legacy vector
    # provenance is advisory only; materialized tenant candidates filter first.
    if embed is not None and ranked and max(h.score for h in ranked) < 0.95:
        try:
            from google.genai import types

            async with asyncio.timeout(3):
                response = await embed(
                    model="gemini-embedding-001",
                    contents=query.normalized,
                    config=types.EmbedContentConfig(output_dimensionality=768),
                )
            values = response.embeddings[0].values
            if valid_vector(values):
                candidates = (
                    select(Product)
                    .where(
                        owner,
                        Product.id.in_([h.product.id for h in ranked]),
                        Product.embedding.is_not(None),
                    )
                    .cte("tenant_candidates")
                    .prefix_with("MATERIALIZED")
                )
                scoped = aliased(Product, candidates)
                distance = scoped.embedding.cosine_distance(values)
                async with session.begin_nested():
                    positions = (
                        await session.execute(
                            select(scoped.id, distance)
                            .where(scoped.seller_id == shop.owner_id)
                            .order_by(distance)
                            .limit(64)
                        )
                    ).all()
                boosts = {
                    identity: 0.02 / (i + 1)
                    for i, (identity, d) in enumerate(positions)
                    if d is not None and math.isfinite(d)
                }
                for hit in ranked:
                    hit.score += boosts.get(hit.product.id, 0)
                result.provenance.append(
                    {
                        "rule": "advisory-vector-rerank-v1",
                        "model": "gemini-embedding-001",
                        "legacy_vector_model": "unverified",
                        "authorizes_match": False,
                    }
                )
        except AutomationBlocked:
            raise
        except Exception:
            result.provenance.append(
                {
                    "rule": "lexical-fallback-v1",
                    "reason": "embedding_unavailable_or_invalid",
                }
            )
    ranked.sort(key=lambda hit: (-hit.score, str(hit.product.id)))
    result.hits = [hit for hit in ranked if hit.available][:top_k]
    result.unavailable = [hit for hit in ranked if not hit.available][:top_k]
    if result.unavailable and not query.ambiguous:
        anchor = result.unavailable[0].product
        # Missing/general taxonomy is not evidence that two products are
        # related. Ask instead of upselling arbitrary uncategorized inventory.
        if normalize(anchor.category or "") in _GENERIC_CATEGORIES:
            return result
        relaxed = replace(query, sizes=(), colors=())
        options = (
            (
                await session.execute(
                    select(Product)
                    .where(
                        owner, Product.category == anchor.category, Product.stock > 0
                    )
                    .order_by(Product.price, Product.id)
                    .limit(16)
                )
            )
            .scalars()
            .all()
        )
        for product in options:
            opt_price = price(product.price)
            if opt_price is None or (
                query.budget_usd is not None and opt_price > query.budget_usd
            ):
                continue
            variants, available = matching_variants(product, relaxed, _color_checks=())
            if available:
                result.alternatives.append(Hit(product, 0.5, variants, True))
            if len(result.alternatives) == 2:
                break
    if query.ambiguous:
        result.clarification = "ambiguous_quantity_or_variant"
    return result
