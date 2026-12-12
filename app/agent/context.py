"""Bounded extractive memory with tenant/channel/source identity; no summary authority."""

from dataclasses import dataclass, field, replace

from sqlalchemy import select
from app.agent.language import (
    analyze,
    normalize,
    script_tokens_normalized,
    sku_tokens,
    sku_tokens_normalized,
    COLORS,
)
from app.models import Shop, Conversation, Message
from app.services.automation import AutomationBlocked


@dataclass(frozen=True)
class Context:
    shop_id: object
    channel: str
    buyer_id: str
    turns: tuple = ()
    summary: tuple = ()
    provenance: dict = field(default_factory=dict)


@dataclass
class _Episode:
    source_message_id: str
    skus: tuple = ()
    concepts: tuple = ()
    tokens: tuple = ()
    assistant_turn: dict | None = None
    name_tokens: set = field(default_factory=set)
    sizes: tuple = ()
    colors: tuple = ()
    budget_usd: object = None
    quantity: int | None = None
    unbound: bool = False


_NON_PRODUCT_INTENTS = frozenset(
    {
        "handoff",
        "injection",
        "shipping",
        "greeting",
        "order_status",
        "hours",
        "returns",
    }
)
_PAYMENT_STOP_PHRASES = (
    "paid",
    "receipt",
    "slip",
    "confirm payment",
    "បង្កាន់ដៃ",
    "បង់ប្រាក់",
    "cod ot",
    "kod ot",
    "អត់",
)
_TOPIC_RETURN_PHRASES = (
    "back to",
    "go back",
    "return to",
    "again",
    "earlier",
    "previous",
    "first",
    "មួយមុន",
    "វិញ",
)
_COLOR_STOP_WORDS = frozenset(
    normalize(form) for forms in COLORS.values() for form in forms
)
_NAME_STOP_WORDS = frozenset(
    "do you have a an the is are me show please price how much in stock size color colour that this one two three four five both them those these earlier previous first second third other back again want would like take buy order about with for what does from into let lets just still also really then well can could will need looking interested actually rather instead make change under budget below usd khr cod khqr aba wing phone address deliver delivery street road house phnom penh siem reap battambang toul kork sen sok bkk costs available".split()
) | _COLOR_STOP_WORDS


def _is_product_assistant_turn(text, skus):
    if skus:
        return True
    return "$" in text or "costs" in text.casefold() or "តម្លៃ" in text


def _episode_has_multiple_products(episode):
    if len(episode.skus) > 1:
        return True
    if episode.assistant_turn is not None:
        return episode.assistant_turn["text"].count("$") >= 2
    return False


def _content_tokens(tokens):
    result = set()
    for token in tokens:
        if token in _NAME_STOP_WORDS:
            continue
        if token.isascii():
            if len(token) >= 4 and not token.isdigit():
                result.add(token)
        elif len(token) >= 3:
            result.add(token)
    return result


def _merge_episode_constraints(episode, prior):
    if prior.sizes:
        episode.sizes = prior.sizes
    if prior.colors:
        episode.colors = prior.colors
    if prior.budget_usd is not None:
        episode.budget_usd = prior.budget_usd
    if prior.quantity is not None:
        episode.quantity = prior.quantity


def _find_matching_name_episode(episodes, q_tokens):
    if not q_tokens:
        return None
    for episode in reversed(episodes):
        overlap = q_tokens & episode.name_tokens
        if len(overlap) >= 2:
            return episode
        if len(overlap) == 1:
            token = next(iter(overlap))
            if (
                len(token) >= 5
                and episode.assistant_turn is not None
                and token in normalize(episode.assistant_turn["text"])
            ):
                return episode
    return None


def _is_payment_question_or_claim(query):
    if "?" in query.original:
        return True
    value = query.normalized
    return any(phrase in value for phrase in _PAYMENT_STOP_PHRASES)


def _merge_checkout_details(query, recent_details, intent):
    if intent != "order" or not recent_details:
        return query.checkout_details
    return tuple(dict.fromkeys((*recent_details, *query.checkout_details)))


async def load_context(session, shop_id, channel, buyer_id):
    conversation = (
        await session.execute(
            select(Conversation)
            .join(Shop, Shop.id == Conversation.shop_id)
            .where(
                Conversation.shop_id == shop_id,
                Conversation.seller_id == Shop.owner_id,
                Conversation.channel == channel,
                Conversation.customer_platform_id == buyer_id,
            )
        )
    ).scalar_one_or_none()
    if conversation is None:
        return Context(shop_id, channel, buyer_id)
    if conversation.is_human_takeover:
        raise AutomationBlocked("Human takeover is active")
    rows = (
        (
            await session.execute(
                select(Message)
                .join(Conversation, Conversation.id == Message.conversation_id)
                .where(
                    Conversation.id == conversation.id,
                    Conversation.shop_id == shop_id,
                    Conversation.channel == channel,
                    Conversation.customer_platform_id == buyer_id,
                    Message.is_draft.is_(False),
                    Message.provider_deleted.is_(False),
                    Message.delivery_status.in_(["received", "sent"]),
                )
                .order_by(Message.created_at.desc(), Message.id.desc())
                .limit(24)
            )
        )
        .scalars()
        .all()
    )
    rows = list(reversed(rows))
    # Extracted snippets retain message IDs, and are explicitly untrusted history.
    summary = tuple(
        {
            "source_message_id": str(row.id),
            "excerpt": row.content[:200],
            "role": row.role,
        }
        for row in rows[:-12]
    )
    turns = []
    remaining = 9000
    for row in reversed(rows[-12:]):
        content = row.content[: min(1000, remaining)]
        if not content:
            break
        turns.append(
            {"source_message_id": str(row.id), "role": row.role, "text": content}
        )
        remaining -= len(content)
    return Context(
        shop_id,
        channel,
        buyer_id,
        tuple(reversed(turns)),
        summary,
        {
            "conversation_id": str(conversation.id),
            "authoritative_for_transactions": False,
        },
    )


def reference_skus(context):
    if context is None:
        return (), None
    for turn in reversed(context.turns):
        # Exact SKU-like strings only; ownership is resolved by the retrieval SQL.
        candidates = sku_tokens(turn["text"])
        if candidates:
            return candidates, turn["source_message_id"]
    return (), None


def contextual_query(query, context):
    """Carry bounded catalog references across turns, never transaction authority.

    Supports single-product follow-ups, multi-product comparisons, topic-return
    by ordinal or natural product name, and checkout-detail continuity across
    bounded histories. Ambiguous multi-product references stay ambiguous.
    Quantity/variant/checkout hints must still be confirmed by trusted code.
    """
    if context is None or not (context.turns or context.summary):
        return query
    if query.intent in _NON_PRODUCT_INTENTS:
        return query
    if query.intent == "payment" and _is_payment_question_or_claim(query):
        return query

    # Extractive older snippets are search hints only; checkout details use only
    # actual recent customer turns. Analyze only customer turns; assistant turns
    # only contribute product anchors and never supply buyer constraints.
    raw_turns = [
        ({**row, "text": row.get("excerpt", "")}, True)
        for row in context.summary[-12:]
    ] + [(row, False) for row in context.turns]

    episodes = []
    current_ep = None
    recent_checkout_details = []
    in_order_flow = False

    for turn, from_summary in raw_turns:
        text = turn.get("text")
        if not text or text == query.original:
            continue
        role = turn["role"]
        if role in {"user", "customer"}:
            prior = analyze(text)
            skus = sku_tokens_normalized(prior.normalized)
            if prior.intent in {"handoff", "injection"}:
                episodes.clear()
                current_ep = None
                recent_checkout_details.clear()
                in_order_flow = False
                continue
            if not from_summary and prior.checkout_details:
                for detail in prior.checkout_details:
                    if detail not in recent_checkout_details:
                        recent_checkout_details.append(detail)
            if prior.intent == "order":
                in_order_flow = True
            if skus:
                existing = next(
                    (ep for ep in reversed(episodes) if ep.skus == skus), None
                )
                if existing is not None:
                    current_ep = existing
                else:
                    current_ep = _Episode(
                        source_message_id=turn["source_message_id"],
                        skus=skus,
                        concepts=prior.concepts,
                        tokens=prior.tokens,
                    )
                    episodes.append(current_ep)
                current_ep.name_tokens.update(_content_tokens(prior.tokens))
                _merge_episode_constraints(current_ep, prior)
            elif prior.concepts:
                if (
                    current_ep is not None
                    and current_ep.concepts == prior.concepts
                    and not current_ep.skus
                ):
                    pass
                else:
                    existing = next(
                        (
                            ep
                            for ep in reversed(episodes)
                            if ep.concepts == prior.concepts and not ep.skus
                        ),
                        None,
                    )
                    if existing is not None:
                        current_ep = existing
                    else:
                        current_ep = _Episode(
                            source_message_id=turn["source_message_id"],
                            concepts=prior.concepts,
                            tokens=prior.tokens,
                        )
                        episodes.append(current_ep)
                current_ep.name_tokens.update(_content_tokens(prior.tokens))
                _merge_episode_constraints(current_ep, prior)
            elif (
                prior.intent in {"discovery", "price", "availability", "order"}
                and not prior.reference
                and (
                    (
                        prior.intent == "discovery"
                        and not (
                            prior.sizes
                            or prior.colors
                            or prior.quantity is not None
                            or prior.budget_usd is not None
                        )
                    )
                    or current_ep is None
                )
            ):
                prior_name_tokens = _content_tokens(prior.tokens)
                matched = _find_matching_name_episode(episodes, prior_name_tokens)
                if matched is not None:
                    current_ep = matched
                elif prior_name_tokens or (
                    prior.intent == "discovery"
                    and not (
                        prior.sizes
                        or prior.colors
                        or prior.quantity is not None
                        or prior.budget_usd is not None
                    )
                ):
                    current_ep = _Episode(
                        source_message_id=turn["source_message_id"],
                        tokens=prior.tokens,
                        name_tokens=set(prior_name_tokens),
                        unbound=True,
                    )
                    episodes.append(current_ep)
                if current_ep is not None:
                    _merge_episode_constraints(current_ep, prior)
            else:
                if current_ep is not None:
                    _merge_episode_constraints(current_ep, prior)
        elif role in {"assistant", "ai"}:
            norm_text = normalize(text)
            skus = sku_tokens_normalized(norm_text)
            if not _is_product_assistant_turn(text, skus):
                continue
            turn_tokens = _content_tokens(script_tokens_normalized(norm_text))
            if skus:
                if (
                    current_ep is not None
                    and not current_ep.unbound
                    and (not current_ep.skus or current_ep.skus == skus)
                ):
                    current_ep.skus = skus
                    current_ep.assistant_turn = turn
                    current_ep.name_tokens.update(turn_tokens)
                elif (
                    current_ep is not None
                    and current_ep.unbound
                    and (turn_tokens & current_ep.name_tokens)
                ):
                    current_ep.skus = skus
                    current_ep.assistant_turn = turn
                    current_ep.unbound = False
                    current_ep.name_tokens.update(turn_tokens)
                else:
                    existing = next(
                        (ep for ep in reversed(episodes) if ep.skus == skus), None
                    )
                    if existing is not None:
                        existing.assistant_turn = turn
                        existing.name_tokens.update(turn_tokens)
                        current_ep = existing
                    else:
                        current_ep = _Episode(
                            source_message_id=turn["source_message_id"],
                            skus=skus,
                            assistant_turn=turn,
                            name_tokens=set(turn_tokens),
                        )
                        episodes.append(current_ep)
            else:
                if current_ep is not None and (
                    current_ep.assistant_turn is None
                    or current_ep.unbound
                    or not current_ep.skus
                ):
                    current_ep.assistant_turn = turn
                    current_ep.unbound = False
                    current_ep.name_tokens.update(turn_tokens)
                else:
                    current_ep = _Episode(
                        source_message_id=turn["source_message_id"],
                        assistant_turn=turn,
                        name_tokens=set(turn_tokens),
                    )
                    episodes.append(current_ep)

    if not episodes:
        if query.reference:
            return replace(
                query,
                rewrites=(*query.rewrites, {"rule": "context-reference-unbound-v2"}),
            )
        return query

    # A payment-method / contact follow-up during an active order flow stays in
    # checkout guidance (never payment confirmation or order creation).
    checkout_followup = (
        query.intent == "payment"
        and in_order_flow
        and bool(query.checkout_details)
    )
    if query.intent == "payment" and not checkout_followup:
        return query
    effective_intent = "order" if checkout_followup else query.intent

    explicit = sku_tokens_normalized(query.normalized)
    latest_ep = episodes[-1]
    return_cue = any(phrase in query.normalized for phrase in _TOPIC_RETURN_PHRASES)

    # 1. Explicit SKU(s): restore prior episode cues only on topic return to the
    #    same SKU; a brand-new SKU never inherits unrelated selections.
    if explicit:
        if len(explicit) == 1:
            matched = next(
                (ep for ep in reversed(episodes) if ep.skus == explicit), None
            )
            if matched is not None and (
                matched is not latest_ep
                or effective_intent == "order"
                or return_cue
            ):
                return replace(
                    query,
                    intent=effective_intent,
                    sizes=query.sizes or matched.sizes,
                    colors=query.colors or matched.colors,
                    budget_usd=query.budget_usd or matched.budget_usd,
                    quantity=query.quantity
                    if query.quantity is not None
                    else (
                        matched.quantity
                        if effective_intent == "order" or return_cue
                        else None
                    ),
                    checkout_details=_merge_checkout_details(
                        query, recent_checkout_details, effective_intent
                    ),
                    rewrites=(
                        *query.rewrites,
                        {
                            "rule": "context-topic-return-v3",
                            "source_message_id": matched.source_message_id,
                        },
                    ),
                )
        if effective_intent == "order" and recent_checkout_details:
            return replace(
                query,
                intent=effective_intent,
                checkout_details=_merge_checkout_details(
                    query, recent_checkout_details, effective_intent
                ),
            )
        return query

    # 2. Explicit concept(s): restore cues only when returning to a matching
    #    earlier category episode; unrelated new categories stay clean.
    if query.concepts:
        q_concepts = set(query.concepts)
        matched = next(
            (
                ep
                for ep in reversed(episodes)
                if ep.concepts
                and (ep.concepts == query.concepts or q_concepts <= set(ep.concepts))
            ),
            None,
        )
        if matched is not None and (
            matched is not latest_ep
            or effective_intent == "order"
            or query.reference
            or return_cue
        ):
            return replace(
                query,
                intent=effective_intent,
                sizes=query.sizes or matched.sizes,
                colors=query.colors or matched.colors,
                budget_usd=query.budget_usd or matched.budget_usd,
                quantity=query.quantity
                if query.quantity is not None
                else (
                    matched.quantity
                    if effective_intent == "order" or return_cue
                    else None
                ),
                checkout_details=_merge_checkout_details(
                    query, recent_checkout_details, effective_intent
                ),
                rewrites=(
                    *query.rewrites,
                    {
                        "rule": "context-topic-return-v3",
                        "source_message_id": matched.source_message_id,
                    },
                ),
            )
        if effective_intent == "order" and recent_checkout_details:
            return replace(
                query,
                intent=effective_intent,
                checkout_details=_merge_checkout_details(
                    query, recent_checkout_details, effective_intent
                ),
            )
        return query

    followup = (
        query.reference
        or bool(query.sizes or query.colors or query.quantity is not None)
        or effective_intent in {"price", "compare", "bargain"}
        or query.budget_usd is not None
        or checkout_followup
        or (effective_intent == "order" and bool(query.checkout_details))
    )

    # 3. Natural-name topic return (e.g. "Back to Lotus silk sampot" after
    #    browsing another product), preserving prior cues for that product.
    if not followup and effective_intent in {"discovery", "order", "price", "availability"}:
        matched = _find_matching_name_episode(episodes, _content_tokens(query.tokens))
        if matched is not None and (
            matched is not latest_ep
            or effective_intent == "order"
            or return_cue
        ):
            return replace(
                query,
                intent=effective_intent,
                sizes=query.sizes or matched.sizes,
                colors=query.colors or matched.colors,
                budget_usd=query.budget_usd or matched.budget_usd,
                quantity=query.quantity
                if query.quantity is not None
                else (
                    matched.quantity
                    if effective_intent == "order" or return_cue
                    else None
                ),
                checkout_details=_merge_checkout_details(
                    query, recent_checkout_details, effective_intent
                ),
                rewrites=(
                    *query.rewrites,
                    {
                        "rule": "context-topic-return-v3",
                        "source_message_id": matched.source_message_id,
                    },
                ),
            )
        return query

    if not followup:
        return query

    product_eps = [ep for ep in episodes if ep.skus or ep.assistant_turn is not None]

    # 4. Multi-product reference ("compare them", "buy both", "ទាំងពីរ").
    #    Do not project one episode's variant filters across unrelated products.
    if effective_intent == "compare" or query.multi_reference:
        collected_skus = []
        anchor_id = None
        for ep in product_eps:
            for sku in ep.skus:
                if sku not in collected_skus:
                    collected_skus.append(sku)
                    anchor_id = ep.source_message_id
        if collected_skus:
            return replace(
                query,
                reference=True,
                multi_reference=True,
                intent=effective_intent,
                checkout_details=_merge_checkout_details(
                    query, recent_checkout_details, effective_intent
                ),
                rewrites=(
                    *query.rewrites,
                    {
                        "rule": "context-catalog-reference-v2",
                        "source_message_id": anchor_id,
                        "skus": collected_skus[:4],
                    },
                ),
            )
        assistant_turns = []
        seen_ids = set()
        for ep in product_eps:
            if (
                ep.assistant_turn is not None
                and ep.assistant_turn["source_message_id"] not in seen_ids
            ):
                seen_ids.add(ep.assistant_turn["source_message_id"])
                assistant_turns.append(ep.assistant_turn)
        if assistant_turns:
            recent_turns = assistant_turns[-4:]
            latest_turn = recent_turns[-1]
            return replace(
                query,
                reference=True,
                multi_reference=True,
                intent=effective_intent,
                checkout_details=_merge_checkout_details(
                    query, recent_checkout_details, effective_intent
                ),
                rewrites=(
                    *query.rewrites,
                    {
                        "rule": "context-name-reference-v3",
                        "source_message_id": latest_turn["source_message_id"],
                        "text": latest_turn["text"][:1000],
                        "texts": [t["text"][:500] for t in recent_turns],
                        "ordinal": None,
                        "multi": True,
                    },
                ),
            )
        return replace(
            query,
            reference=True,
            rewrites=(*query.rewrites, {"rule": "context-reference-unbound-v2"}),
        )

    # 5. Ordinal / topic-return pronoun reference ("first one", "second one",
    #    "earlier one", "មួយដំបូង", "មួយមុន").
    if query.reference_ordinal is not None:
        if not product_eps:
            return replace(
                query,
                reference=True,
                rewrites=(*query.rewrites, {"rule": "context-reference-unbound-v2"}),
            )
        ordinal = query.reference_ordinal
        last_prod = product_eps[-1]
        in_last_list = ordinal >= 0 and (
            len(product_eps) == 1 or _episode_has_multiple_products(last_prod)
        )
        if in_last_list:
            target_ep = last_prod
            resolved_intent = (
                "availability"
                if effective_intent in {"unknown", "discovery"}
                and (query.sizes or query.colors or query.quantity is not None)
                else effective_intent
            )
            if target_ep.skus:
                selected_skus = (
                    target_ep.skus[ordinal : ordinal + 1]
                    if len(target_ep.skus) > 1
                    else (target_ep.skus if ordinal == 0 else ())
                )
                if not selected_skus:
                    return replace(
                        query,
                        reference=True,
                        rewrites=(
                            *query.rewrites,
                            {"rule": "context-reference-unbound-v2"},
                        ),
                    )
                return replace(
                    query,
                    reference=True,
                    intent=resolved_intent,
                    sizes=query.sizes or target_ep.sizes,
                    colors=query.colors or target_ep.colors,
                    budget_usd=query.budget_usd or target_ep.budget_usd,
                    quantity=query.quantity
                    if query.quantity is not None
                    else (
                        target_ep.quantity
                        if resolved_intent == "order"
                        else None
                    ),
                    checkout_details=_merge_checkout_details(
                        query, recent_checkout_details, resolved_intent
                    ),
                    rewrites=(
                        *query.rewrites,
                        {
                            "rule": "context-catalog-reference-v2",
                            "source_message_id": target_ep.source_message_id,
                            "skus": list(selected_skus),
                        },
                    ),
                )
            if target_ep.assistant_turn is not None:
                anchor = target_ep.assistant_turn
                return replace(
                    query,
                    reference=True,
                    intent=resolved_intent,
                    sizes=query.sizes or target_ep.sizes,
                    colors=query.colors or target_ep.colors,
                    budget_usd=query.budget_usd or target_ep.budget_usd,
                    quantity=query.quantity
                    if query.quantity is not None
                    else (
                        target_ep.quantity
                        if resolved_intent == "order"
                        else None
                    ),
                    checkout_details=_merge_checkout_details(
                        query, recent_checkout_details, resolved_intent
                    ),
                    rewrites=(
                        *query.rewrites,
                        {
                            "rule": "context-name-reference-v3",
                            "source_message_id": anchor["source_message_id"],
                            "text": anchor["text"][:1000],
                            "ordinal": ordinal,
                        },
                    ),
                )
        else:
            target_idx = (len(product_eps) - 2) if ordinal == -1 else ordinal
            if not (0 <= target_idx < len(product_eps)):
                return replace(
                    query,
                    reference=True,
                    rewrites=(
                        *query.rewrites,
                        {"rule": "context-reference-unbound-v2"},
                    ),
                )
            target_ep = product_eps[target_idx]
            resolved_intent = (
                "availability"
                if effective_intent in {"unknown", "discovery"}
                and (query.sizes or query.colors or query.quantity is not None)
                else effective_intent
            )
            inherited_qty = (
                query.quantity
                if query.quantity is not None
                else target_ep.quantity
            )
            if target_ep.skus:
                return replace(
                    query,
                    reference=True,
                    intent=resolved_intent,
                    sizes=query.sizes or target_ep.sizes,
                    colors=query.colors or target_ep.colors,
                    budget_usd=query.budget_usd or target_ep.budget_usd,
                    quantity=inherited_qty,
                    checkout_details=_merge_checkout_details(
                        query, recent_checkout_details, resolved_intent
                    ),
                    rewrites=(
                        *query.rewrites,
                        {
                            "rule": "context-catalog-reference-v2",
                            "source_message_id": target_ep.source_message_id,
                            "skus": list(target_ep.skus),
                        },
                    ),
                )
            if target_ep.assistant_turn is not None:
                anchor = target_ep.assistant_turn
                return replace(
                    query,
                    reference=True,
                    intent=resolved_intent,
                    sizes=query.sizes or target_ep.sizes,
                    colors=query.colors or target_ep.colors,
                    budget_usd=query.budget_usd or target_ep.budget_usd,
                    quantity=inherited_qty,
                    checkout_details=_merge_checkout_details(
                        query, recent_checkout_details, resolved_intent
                    ),
                    rewrites=(
                        *query.rewrites,
                        {
                            "rule": "context-name-reference-v3",
                            "source_message_id": anchor["source_message_id"],
                            "text": anchor["text"][:1000],
                            "ordinal": None,
                        },
                    ),
                )

    # 6. Standard single-topic follow-up on the latest episode.
    if latest_ep.unbound:
        return replace(
            query,
            reference=True,
            rewrites=(*query.rewrites, {"rule": "context-reference-unbound-v2"}),
        )

    resolved_intent = (
        "availability"
        if effective_intent in {"unknown", "discovery"}
        and (query.sizes or query.colors or query.quantity is not None)
        else effective_intent
    )
    inherited_qty = (
        query.quantity
        if query.quantity is not None
        else (latest_ep.quantity if resolved_intent == "order" else None)
    )
    merged_checkout = _merge_checkout_details(
        query, recent_checkout_details, resolved_intent
    )

    if latest_ep.concepts and not latest_ep.skus and not query.reference:
        return replace(
            query,
            concepts=latest_ep.concepts,
            tokens=latest_ep.tokens,
            intent="availability"
            if effective_intent in {"unknown", "discovery"}
            else effective_intent,
            sizes=query.sizes or latest_ep.sizes,
            colors=query.colors or latest_ep.colors,
            budget_usd=query.budget_usd or latest_ep.budget_usd,
            quantity=inherited_qty,
            checkout_details=merged_checkout,
            rewrites=(
                *query.rewrites,
                {
                    "rule": "context-attributes-v3",
                    "source_message_id": latest_ep.source_message_id,
                },
            ),
        )

    if latest_ep.skus:
        return replace(
            query,
            reference=True,
            intent=resolved_intent,
            sizes=query.sizes or latest_ep.sizes,
            colors=query.colors or latest_ep.colors,
            budget_usd=query.budget_usd or latest_ep.budget_usd,
            quantity=inherited_qty,
            checkout_details=merged_checkout,
            rewrites=(
                *query.rewrites,
                {
                    "rule": "context-catalog-reference-v2",
                    "source_message_id": latest_ep.source_message_id,
                    "skus": list(latest_ep.skus),
                },
            ),
        )

    if latest_ep.assistant_turn is not None:
        anchor = latest_ep.assistant_turn
        return replace(
            query,
            reference=True,
            intent=resolved_intent,
            sizes=query.sizes or latest_ep.sizes,
            colors=query.colors or latest_ep.colors,
            budget_usd=query.budget_usd or latest_ep.budget_usd,
            quantity=inherited_qty,
            checkout_details=merged_checkout,
            rewrites=(
                *query.rewrites,
                {
                    "rule": "context-name-reference-v3",
                    "source_message_id": anchor["source_message_id"],
                    "text": anchor["text"][:1000],
                    "ordinal": None,
                },
            ),
        )

    return replace(
        query,
        reference=True,
        rewrites=(*query.rewrites, {"rule": "context-reference-unbound-v2"}),
    )


def preview_context(shop_id, channel, buyer_id, history):
    """Caller-supplied preview history is untrusted and never persisted/acted on."""
    if len(history) > 24 or sum(len(t["text"]) for t in history) > 16000:
        raise ValueError("Preview history exceeds the bounded context")
    turns = tuple(
        {"role": t["role"], "text": t["text"], "source_message_id": f"preview-{i}"}
        for i, t in enumerate(history)
        if t["role"] in {"user", "assistant"}
    )
    return Context(
        shop_id,
        channel,
        buyer_id,
        turns,
        provenance={"preview_only": True, "authoritative_for_transactions": False},
    )
