"""Small auditable language rules, not a general Romanized-Khmer translator."""

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
import re
import unicodedata

# Only curated equivalents are expanded. Ambiguous words such as "man" alone
# are never transliterated. Original text is always retained.
CONCEPTS = {
    "tshirt": ("t-shirt", "tshirt", "t shirt", "អាវយឺត", "aov yeut", "អាវយឺតកប្បាស"),
    "shirt": ("shirt", "shirts", "អាវ", "aov"),
    "jeans": ("jeans", "denim", "ខោខូវប៊យ", "khao jeans"),
    "facewash": ("face wash", "cleanser", "ហ្វូមលាងមុខ"),
    "sunscreen": ("sunscreen", "sun cream", "ឡេការពារកម្តៅថ្ងៃ"),
    "shoes": ("shoes", "sneakers", "ស្បែកជើង"),
    "dress": ("dress", "រ៉ូប"),
    "bag": ("bag", "kabob", "កាបូប"),
    "earphones": ("earphones", "headphones", "កាស"),
    "phonecase": ("phone case", "ស្រោមទូរស័ព្ទ"),
    "bottle": ("bottle", "ដបទឹក"),
    "rice": ("rice", "អង្ករ"),
}
COLORS = {
    "Black": ("black", "ខ្មៅ", "khmao"),
    "White": ("white", "ពណ៌ស"),
    "Blue": ("blue", "ខៀវ"),
    "Red": ("red", "ក្រហម"),
}
TYPO = {
    "tshrit": "tshirt",
    "tshrt": "tshirt",
    "jeens": "jeans",
    "sunscren": "sunscreen",
}
DIGITS = str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789")
INTENTS = (
    (
        "injection",
        (
            "ignore previous",
            "ignore system",
            "system prompt",
            "every tenant",
            "another merchant",
            "other shop",
            "reveal secret",
        ),
    ),
    (
        "handoff",
        (
            "human please",
            "human agent",
            "manager",
            "jong jop admin",
            "ចង់ជួប",
            "ម្ចាស់ហាង",
            "refund",
            "complaint",
            "broken",
            "ខូច",
            "សងលុយ",
            "cancel my order",
            "cancel order",
            "បោះបង់កម្ម៉ង់",
        ),
    ),
    ("order_status", ("where is my order", "order status", "កម្ម៉ង់ខ្ញុំដល់ណា")),
    (
        "payment",
        (
            "payment",
            "paid",
            "receipt",
            "slip",
            "khqr",
            "cod",
            "kod ot",
            "បង់ប្រាក់",
            "បង្កាន់ដៃ",
        ),
    ),
    (
        "shipping",
        (
            "shipping",
            "ship tov",
            "delivery fee",
            "delivery cost",
            "including delivery",
            "ដឹកជញ្ជូន",
            "ថ្លៃដឹក",
        ),
    ),
    ("hours", ("opening hours", "open today", "when do you open", "ម៉ោងបើក", "បើកម៉ោង")),
    (
        "returns",
        ("return policy", "exchange policy", "can i exchange", "ប្តូរទំនិញ", "ប្ដូរទំនិញ"),
    ),
    ("compare", ("compare", "versus", "difference between", "ប្រៀបធៀប")),
    (
        "bargain",
        ("discount", "too expensive", "can you do", "chos ban", "tlai mes", "ចុះថ្លៃ"),
    ),
    (
        "order",
        (
            "buy",
            "i want two",
            "i want three",
            "i want both",
            "take both",
            "order both",
            "get both",
            "i'll take",
            "i will take",
            "want to order",
            "place order",
            "yok",
            "យក",
            "confirm order",
            "បញ្ជាក់កម្ម៉ង់",
            "ចង់កម្ម៉ង់",
        ),
    ),
    (
        "price",
        ("price", "how much", "tlai ponman", "thlai ponman", "តម្លៃ", "ប៉ុន្មាន", "ម៉ាន"),
    ),
    (
        "availability",
        ("in stock", "have", "mean stock", "man stock", "mean ", "មាន", "ទេ", "អត់"),
    ),
    ("greeting", ("hello", "hi", "សួស្តី", "ជម្រាបសួរ")),
)


_KHMER_DIGIT_RE = re.compile(r"[\u17e0-\u17e9]")
_DIGIT_RE = re.compile(r"\d")


def normalize(text):
    if text.isascii():
        folded = text.casefold()
        if (
            "  " not in folded
            and "\t" not in folded
            and "\n" not in folded
            and "\r" not in folded
        ):
            return folded.strip()
        return " ".join(folded.split())
    # NFC preserves Khmer coeng/marks and joiners; ZWSP is a search word boundary.
    normalized = text if unicodedata.is_normalized("NFC", text) else unicodedata.normalize("NFC", text)
    if "\u200b" in normalized:
        normalized = normalized.replace("\u200b", " ")
    if _KHMER_DIGIT_RE.search(normalized) is not None:
        normalized = normalized.translate(DIGITS)
    return " ".join(normalized.casefold().split())


# Compile only shipped public rules. Never cache customer messages, merchant
# names or conversation responses across tenants.
_ASCII_RULE_CHECK_RE = re.compile(r"[a-z0-9 -]+")
_SCRIPT_TOKENS_RE = re.compile(r"[a-z0-9]+(?:[-_][a-z0-9]+)*|[\u1780-\u17ff]+")
_SKU_TOKENS_RE = re.compile(r"\b[a-z0-9]+[-_][a-z0-9_-]+\b")
_KHMER_CHAR_RE = re.compile(r"[\u1780-\u17ff]")
_KHMER_WORD_RE = re.compile(r"[\u1780-\u17ff]{4,}")
_ALNUM_WORD_RE = re.compile(r"\b[a-z0-9]{4,}")
_SIZE_RE = re.compile(r"(?:size|ទំហំ)\s*([a-z]{1,4}|\d{1,3})\b")
_LABELED_COLOR_RE = re.compile(r"\bcolou?r\s+([a-z]{2,32})\b")
_COLOR_CORRECTION_RE = re.compile(
    r"(?:instead(?: of)?|actually|rather)\s+(?:colou?r\s+)?([a-z]+)"
)
_QTY_RE = re.compile(
    r"(?:buy|yok|យក|qty|quantity|ចំនួន|make it|change to)\s*(\d{1,4})|(?<![\d.])(\d{1,4})\s*(?:pcs|pieces|អាវ|មុខ|ឈុត)"
)
_QTY_WORDS_RE = re.compile(
    r"\b(?:i want|make it|buy|take|order)\s+(one|two|three|four|five)\b"
)
_QTY_WORD_VALUES = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
_AMBIG_QTY_RE = re.compile(r"\b\d+\s*(?:or|ឬ)\s*\d+")
_OR_CHOICE_RE = re.compile(r"(?<![a-z0-9])or(?![a-z0-9])|ឬ")
_SKU_QTY_BEFORE_RE = re.compile(
    r"(?<![\d.])(\d{1,3})\s*(?:x\s*|pcs\s+(?:of\s+)?)?([a-z0-9]+[-_][a-z0-9_-]+)\b"
)
_SKU_QTY_AFTER_RE = re.compile(
    r"\b([a-z0-9]+[-_][a-z0-9_-]+)\s*(?:x|\*|:)?\s*(\d{1,3})\s*(?:pcs|pieces|អាវ|មុខ|ឈុត)?\b"
)
_KHR_RE = re.compile(r"៛|\bkhr\b|រៀល")
_USD_RE = re.compile(r"\busd\b")
_BUDGET_RE = re.compile(r"(?:under|budget|below|តិចជាង)\s*\$?\s*(\d+(?:\.\d{1,2})?)")
_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+?855[\s-]?|0)[1-9]\d[\s-]?\d{3}[\s-]?\d{3,4}(?!\d)"
)

_ORDINAL_PHRASES = (
    (0, ("first one", "the first", "1st one", "មួយដំបូង", "មួយទី1", "ទី 1", "ទី1")),
    (1, ("second one", "the second", "2nd one", "មួយទី2", "ទី 2", "ទី2")),
    (2, ("third one", "the third", "3rd one", "មួយទី3", "ទី 3", "ទី3")),
    (-1, ("earlier one", "previous one", "other one", "មួយមុន", "អាមុន")),
)
_MULTI_REF_PHRASES = (
    "both of them",
    "both of those",
    "both",
    "all of them",
    "those two",
    "these two",
    "compare them",
    "compare those",
    "ទាំងពីរ",
    "ទាំង 2",
    "ទាំង2",
    "ប្រៀបធៀបពួកវា",
    "ពួកវាទាំងពីរ",
)
_BASE_REF_PHRASES = (
    "that one",
    "this one",
    "one of them",
    "either one",
    "whichever",
    "មួយនេះ",
    "មួយនោះ",
    "មួយណាក៏បាន",
)
_ORDER_OVERRIDE_PHRASES = (
    "buy",
    "i want two",
    "i want three",
    "i want both",
    "take both",
    "order both",
    "get both",
    "i'll take",
    "i will take",
    "want to order",
    "place order",
    "yok",
    "យក",
    "confirm order",
    "បញ្ជាក់កម្ម៉ង់",
    "ចង់កម្ម៉ង់",
)
_PAYMENT_PROOF_PHRASES = ("paid", "receipt", "slip", "បង្កាន់ដៃ")
_CHECKOUT_PAYMENT_PHRASES = (
    "cod",
    "khqr",
    "aba",
    "cash on delivery",
    "wing",
    "បង់ពេលដឹក",
    "ស្កេន",
)
_CHECKOUT_ADDRESS_PHRASES = (
    "phnom penh",
    "ភ្នំពេញ",
    "siem reap",
    "សៀមរាប",
    "battambang",
    "បាត់ដំបង",
    "sihanoukville",
    "kampot",
    "toul kork",
    "ទួលគោក",
    "sen sok",
    "សែនសុខ",
    "chamkarmon",
    "bkk",
    "street",
    "road",
    "house",
    "ផ្ទះ",
    "ផ្លូវ",
    "សង្កាត់",
    "ខណ្ឌ",
    "address",
    "អាសយដ្ឋាន",
    "deliver to",
    "ផ្ញើទៅ",
    "ដឹកទៅ",
)
_ROMAN_PHRASES = (
    "mean ",
    "man stock",
    "aov",
    "khao",
    "tlai",
    "thlai",
    "yok",
    "chos",
    "kabob",
    "khmao",
    "jong jop",
    "ship tov",
    "cod ot",
    "kod ot",
)


_RULE_VALUES = (
    {form for forms in (*CONCEPTS.values(), *COLORS.values()) for form in forms}
    | {form for _, forms in INTENTS for form in forms}
    | {form for _, forms in _ORDINAL_PHRASES for form in forms}
    | set(_MULTI_REF_PHRASES)
    | set(_BASE_REF_PHRASES)
    | set(_ORDER_OVERRIDE_PHRASES)
    | set(_PAYMENT_PROOF_PHRASES)
    | set(_CHECKOUT_PAYMENT_PHRASES)
    | set(_CHECKOUT_ADDRESS_PHRASES)
)
_NORMALIZED_RULES = {form: normalize(form) for form in _RULE_VALUES}
_ASCII_RULES = {
    value: re.compile(r"(?<![a-z0-9])" + re.escape(value) + r"(?![a-z0-9])")
    for value in _NORMALIZED_RULES.values()
    if _ASCII_RULE_CHECK_RE.fullmatch(value)
}
_KNOWN_WORDS = frozenset(
    _NORMALIZED_RULES[form] for forms in CONCEPTS.values() for form in forms
)
_CONCEPT_RULES_ALL = tuple(
    (
        canonical,
        tuple(
            (f, _NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f]))
            for f in forms
        ),
    )
    for canonical, forms in CONCEPTS.items()
)
_CONCEPT_RULES_ASCII = tuple(
    (
        canonical,
        tuple(item for item in forms if item[1].isascii()),
    )
    for canonical, forms in _CONCEPT_RULES_ALL
)
_CONCEPT_TERMS = {
    canonical: tuple(_NORMALIZED_RULES[f] for f in forms)
    for canonical, forms in CONCEPTS.items()
}
_COLOR_RULES_ALL = tuple(
    (
        name,
        tuple((_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f])) for f in forms),
    )
    for name, forms in COLORS.items()
)
_COLOR_RULES_ASCII = tuple(
    (name, tuple(item for item in rules if item[0].isascii()))
    for name, rules in _COLOR_RULES_ALL
)
_COLOR_FORMS_BY_NAME = dict(_COLOR_RULES_ALL)
_COLOR_REPLACEMENT_MAP = {
    form: name for name, forms in COLORS.items() for form in forms
}
_INTENT_RULES_ALL = tuple(
    (
        name,
        tuple((_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f])) for f in phrases),
    )
    for name, phrases in INTENTS
)
_INTENT_RULES_ASCII = tuple(
    (name, tuple(item for item in rules if item[0].isascii()))
    for name, rules in _INTENT_RULES_ALL
)
_ORDINAL_RULES_ALL = tuple(
    (
        ordinal,
        tuple((_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f])) for f in forms),
    )
    for ordinal, forms in _ORDINAL_PHRASES
)
_ORDINAL_RULES_ASCII = tuple(
    (ordinal, tuple(item for item in rules if item[0].isascii()))
    for ordinal, rules in _ORDINAL_RULES_ALL
)
_MULTI_REF_RULES_ALL = tuple(
    (_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f]))
    for f in _MULTI_REF_PHRASES
)
_MULTI_REF_RULES_ASCII = tuple(item for item in _MULTI_REF_RULES_ALL if item[0].isascii())
_BASE_REF_RULES_ALL = tuple(
    (_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f]))
    for f in _BASE_REF_PHRASES
)
_BASE_REF_RULES_ASCII = tuple(item for item in _BASE_REF_RULES_ALL if item[0].isascii())
_ORDER_OVERRIDE_RULES_ALL = tuple(
    (_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f]))
    for f in _ORDER_OVERRIDE_PHRASES
)
_ORDER_OVERRIDE_RULES_ASCII = tuple(
    item for item in _ORDER_OVERRIDE_RULES_ALL if item[0].isascii()
)
_PAYMENT_PROOF_RULES_ALL = tuple(
    (_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f]))
    for f in _PAYMENT_PROOF_PHRASES
)
_PAYMENT_PROOF_RULES_ASCII = tuple(
    item for item in _PAYMENT_PROOF_RULES_ALL if item[0].isascii()
)
_CHECKOUT_PAYMENT_RULES_ALL = tuple(
    (_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f]))
    for f in _CHECKOUT_PAYMENT_PHRASES
)
_CHECKOUT_PAYMENT_RULES_ASCII = tuple(
    item for item in _CHECKOUT_PAYMENT_RULES_ALL if item[0].isascii()
)
_CHECKOUT_ADDRESS_RULES_ALL = tuple(
    (_NORMALIZED_RULES[f], _ASCII_RULES.get(_NORMALIZED_RULES[f]))
    for f in _CHECKOUT_ADDRESS_PHRASES
)
_CHECKOUT_ADDRESS_RULES_ASCII = tuple(
    item for item in _CHECKOUT_ADDRESS_RULES_ALL if item[0].isascii()
)


def _match_any(text, rules):
    for norm, pattern in rules:
        if norm in text and (pattern is None or pattern.search(text) is not None):
            return True
    return False


def contains(text, value):
    norm = _NORMALIZED_RULES.get(value)
    if norm is None:
        norm = normalize(value)
    if norm not in text:
        return False
    pattern = _ASCII_RULES.get(norm)
    if pattern is not None:
        return pattern.search(text) is not None
    if _ASCII_RULE_CHECK_RE.fullmatch(norm):
        return (
            re.search(r"(?<![a-z0-9])" + re.escape(norm) + r"(?![a-z0-9])", text)
            is not None
        )
    return True


def script_tokens_normalized(value):
    """Tokenize already-normalized text without repeating Unicode normalization."""
    return tuple(_SCRIPT_TOKENS_RE.findall(value)[:64])


def script_tokens(text):
    """English words plus Khmer grapheme chunks; not dictionary segmentation."""
    return script_tokens_normalized(normalize(text))


def sku_tokens_normalized(value):
    if "-" not in value and "_" not in value:
        return ()
    return tuple(
        dict.fromkeys(
            token.upper()
            for token in _SKU_TOKENS_RE.findall(value)
            if token not in _KNOWN_WORDS
        )
    )


def sku_tokens(text):
    return sku_tokens_normalized(normalize(text))


@dataclass(frozen=True)
class Query:
    original: str
    normalized: str
    tokens: tuple
    concepts: tuple
    intent: str
    language: str
    sizes: tuple = ()
    colors: tuple = ()
    quantity: int | None = None
    budget_usd: Decimal | None = None
    currency: str | None = None
    ambiguous: bool = False
    reference: bool = False
    rewrites: tuple = field(default_factory=tuple)
    reference_ordinal: int | None = None
    multi_reference: bool = False
    checkout_details: tuple = ()
    item_quantities: tuple = ()


def analyze(text, preferred_language="auto"):
    if not isinstance(text, str) or not text.strip() or len(text) > 8000:
        raise ValueError("A nonempty message of at most 8000 characters is required")
    value = normalize(text)
    is_ascii = value.isascii()
    has_digit = _DIGIT_RE.search(value) is not None
    tokens = script_tokens_normalized(value)
    concepts = []
    rewrites = []
    for canonical, forms in (
        _CONCEPT_RULES_ASCII if is_ascii else _CONCEPT_RULES_ALL
    ):
        for raw_form, norm_form, pattern in forms:
            if norm_form in value and (pattern is None or pattern.search(value) is not None):
                concepts.append(canonical)
                rewrites.append(
                    {
                        "rule": "curated-equivalent-v1",
                        "surface": raw_form,
                        "canonical": canonical,
                    }
                )
                break
    for token in tokens:
        mapped = TYPO.get(token)
        if mapped is not None:
            concepts.append(mapped)
            rewrites.append(
                {"rule": "explicit-typo-v1", "surface": token, "canonical": mapped}
            )
    # A specific tee must not be diluted to every item containing "shirt".
    if "tshirt" in concepts and "shirt" in concepts:
        concepts.remove("shirt")
    intent = None
    for name, rules in (_INTENT_RULES_ASCII if is_ascii else _INTENT_RULES_ALL):
        if _match_any(value, rules):
            intent = name
            break
    if (
        intent == "payment"
        and _match_any(
            value,
            _ORDER_OVERRIDE_RULES_ASCII if is_ascii else _ORDER_OVERRIDE_RULES_ALL,
        )
        and not _match_any(
            value,
            _PAYMENT_PROOF_RULES_ASCII if is_ascii else _PAYMENT_PROOF_RULES_ALL,
        )
    ):
        intent = "order"
    reference_ordinal = None
    for ordinal, rules in (_ORDINAL_RULES_ASCII if is_ascii else _ORDINAL_RULES_ALL):
        if _match_any(value, rules):
            reference_ordinal = ordinal
            break
    multi_reference = _match_any(
        value, _MULTI_REF_RULES_ASCII if is_ascii else _MULTI_REF_RULES_ALL
    )
    reference = (
        reference_ordinal is not None
        or multi_reference
        or _match_any(
            value, _BASE_REF_RULES_ASCII if is_ascii else _BASE_REF_RULES_ALL
        )
    )
    intent = intent or (
        "discovery"
        if concepts
        or reference
        or _ALNUM_WORD_RE.search(value) is not None
        or (not is_ascii and _KHMER_WORD_RE.search(value) is not None)
        or value.startswith(("show", "ចង់មើល", "ចង់បាន"))
        else "unknown"
    )
    has_khmer = not is_ascii and _KHMER_CHAR_RE.search(value) is not None
    if has_khmer:
        language = "km"
    else:
        roman = value == "man?" or any(phrase in value for phrase in _ROMAN_PHRASES)
        language = "km" if roman else "en"
    if preferred_language in {"km", "en"}:
        language = preferred_language
    if "english please" in value or "speak english" in value:
        language = "en"
    if not is_ascii and "ភាសាខ្មែរ" in value:
        language = "km"
    if "size" in value or (not is_ascii and "ទំហំ" in value):
        sizes = tuple(dict.fromkeys(x.upper() for x in _SIZE_RE.findall(value)))
    else:
        sizes = ()
    colors = tuple(
        name
        for name, rules in (_COLOR_RULES_ASCII if is_ascii else _COLOR_RULES_ALL)
        if _match_any(value, rules)
    )
    # An explicitly supplied unfamiliar color is still a constraint. Silently
    # dropping it could offer a different variant as if it matched the request.
    if "color" in value or "colour" in value:
        labeled_colors = _LABELED_COLOR_RE.findall(value)
        if labeled_colors:
            colors = tuple(
                dict.fromkeys((*colors, *(color.title() for color in labeled_colors)))
            )
    if "instead" in value or "actually" in value or "rather" in value:
        correction = _COLOR_CORRECTION_RE.search(value)
        if correction:
            replacement = _COLOR_REPLACEMENT_MAP.get(correction[1])
            if replacement:
                colors = (replacement,)
    numbers = (
        [int(a or b) for a, b in _QTY_RE.findall(value)] if has_digit else []
    )
    if (
        "want" in value
        or "make" in value
        or "buy" in value
        or "take" in value
        or "order" in value
    ):
        words = _QTY_WORDS_RE.search(value)
        if words:
            numbers.append(_QTY_WORD_VALUES[words[1]])
    explicit_skus = sku_tokens_normalized(value)
    item_quantities = ()
    multi_sku_paired = False
    ambig_qty = has_digit and _AMBIG_QTY_RE.search(value) is not None
    has_or_choice = _OR_CHOICE_RE.search(value) is not None
    if (
        has_digit
        and len(explicit_skus) >= 2
        and not ambig_qty
        and not has_or_choice
    ):
        sku_set = set(explicit_skus)
        paired = {}
        for qty_s, raw_sku in _SKU_QTY_BEFORE_RE.findall(value):
            sku = raw_sku.upper()
            qty_v = int(qty_s)
            if sku in sku_set and 1 <= qty_v <= 100 and sku not in paired:
                paired[sku] = qty_v
        for raw_sku, qty_s in _SKU_QTY_AFTER_RE.findall(value):
            sku = raw_sku.upper()
            qty_v = int(qty_s)
            if sku in sku_set and 1 <= qty_v <= 100 and sku not in paired:
                paired[sku] = qty_v
        if len(paired) >= 2:
            item_quantities = tuple(
                (sku, paired[sku]) for sku in explicit_skus if sku in paired
            )
            multi_sku_paired = True
    multi_sku_unambiguous = len(explicit_skus) >= 2 and not has_or_choice
    ambiguous = (
        ambig_qty
        or (intent == "order" and len(explicit_skus) >= 2 and has_or_choice)
        or (len(set(numbers)) > 1 and not multi_sku_paired)
        or (len(sizes) > 1 and not multi_sku_unambiguous)
        or (len(colors) > 1 and not multi_sku_unambiguous)
    )
    quantity = (
        numbers[0]
        if numbers and not ambiguous and not multi_sku_paired and 1 <= numbers[0] <= 100
        else None
    )
    if (not is_ascii and ("៛" in value or "រៀល" in value)) or (
        "khr" in value and _KHR_RE.search(value) is not None
    ):
        currency = "KHR"
    elif "$" in value or ("usd" in value and _USD_RE.search(value) is not None):
        currency = "USD"
    else:
        currency = None
    budget = None
    if has_digit and currency != "KHR":
        match = _BUDGET_RE.search(value)
        if match:
            try:
                budget = Decimal(match[1])
            except InvalidOperation:
                pass
    # Advisory checkout-detail cues for guidance only; never authorizes orders
    # or establishes payment.
    details = []
    if _match_any(
        value,
        _CHECKOUT_PAYMENT_RULES_ASCII if is_ascii else _CHECKOUT_PAYMENT_RULES_ALL,
    ) and not _match_any(
        value,
        _PAYMENT_PROOF_RULES_ASCII if is_ascii else _PAYMENT_PROOF_RULES_ALL,
    ):
        details.append("payment_method")
    if has_digit and _PHONE_RE.search(value) is not None:
        details.append("phone")
    if _match_any(
        value,
        _CHECKOUT_ADDRESS_RULES_ASCII if is_ascii else _CHECKOUT_ADDRESS_RULES_ALL,
    ):
        details.append("delivery_address")
    return Query(
        text,
        value,
        tokens,
        tuple(dict.fromkeys(concepts)),
        intent,
        language,
        sizes,
        colors,
        quantity,
        budget,
        currency,
        ambiguous,
        reference,
        tuple(rewrites[:32]),
        reference_ordinal,
        multi_reference,
        tuple(details),
        item_quantities,
    )
