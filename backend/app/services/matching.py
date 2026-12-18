import re
from typing import Any

from app.models import Product, MarketplaceListing, MatchStatus


def normalize_text(value: str | None) -> str:
    """Normalize text while preserving word boundaries."""
    if not value:
        return ""
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def normalize_compact(value: str | None) -> str:
    """Remove punctuation and spaces for model-number comparison."""
    if not value:
        return ""
    return re.sub(r"[^a-z0-9]", "", value.lower())


def _normalize_capacity(value: str | None) -> str | None:
    """Normalize a known capacity value such as 8GB or 1 TB."""
    if not value:
        return None

    match = re.search(r"(\d+(?:\.\d+)?)\s*(gb|tb)\b", str(value).lower())
    return f"{match.group(1)}{match.group(2)}" if match else None


def extract_storage(text: str) -> str | None:
    """Extract storage while ignoring values explicitly labelled as RAM."""
    capacities = []
    lowered = text.lower()

    for match in re.finditer(r"\b(\d+(?:\.\d+)?)\s*(gb|tb)\b", lowered):
        prefix = lowered[max(0, match.start() - 20):match.start()]
        following = lowered[match.end():]

        if re.match(r"\s*ram\b", following):
            continue
        if (
            re.search(r"\bram\s*$", prefix)
            and not re.search(r"\d+(?:\.\d+)?\s*(?:gb|tb)\s*ram\s*$", prefix)
        ):
            continue

        capacities.append(f"{match.group(1)}{match.group(2)}")

    return capacities[-1] if capacities else None


def extract_ram(text: str) -> str | None:
    """Extract RAM only when it is explicitly labelled."""
    match = re.search(
        r"\b(\d+(?:\.\d+)?)\s*gb\s*ram\b"
        r"|\bram\s*(\d+(?:\.\d+)?)\s*gb\b",
        text.lower(),
    )
    if not match:
        return None
    return f"{match.group(1) or match.group(2)}gb"


def get_product_specifications(product: Product) -> dict[str, str | None]:
    """Collect important specifications from a canonical product."""
    attributes = product.attributes or {}
    variant_text = product.variant or ""

    storage = (
        _normalize_capacity(str(attributes.get("storage", "")))
        or extract_storage(variant_text)
    )
    ram = (
        _normalize_capacity(str(attributes.get("ram", "")))
        or extract_ram(variant_text)
    )

    return {"storage": storage, "ram": ram}


def _extract_model_tokens(title: str) -> set[str]:
    """Extract model identifiers without treating capacities as models."""
    tokens = normalize_text(title).split()
    ignored = {"4g", "5g", "lte", "wifi", "wi", "bluetooth"}
    model_family_words = {
        "iphone", "ipad", "galaxy", "pixel", "oneplus", "redmi",
        "poco", "realme", "vivo", "oppo", "nord", "note", "xperia",
    }
    model_tokens: set[str] = set()

    for index, token in enumerate(tokens):
        if token in ignored or re.fullmatch(r"\d+(?:\.\d+)?(?:gb|tb)", token):
            continue

        if re.fullmatch(r"[a-z]+\d+[a-z]*", token):
            model_tokens.add(token)
            base = re.match(r"([a-z]+\d+)", token)
            if base:
                model_tokens.add(base.group(1))

        if (
            token.isdigit()
            and index > 0
            and tokens[index - 1] in model_family_words
            and int(token) < 100
        ):
            model_tokens.add(token)

    # Samsung-style model suffixes (S24 FE, S25 FE) are significant.
    for index in range(len(tokens) - 1):
        left = tokens[index]
        right = tokens[index + 1]
        if re.fullmatch(r"[a-z]+\d+", left) and re.fullmatch(r"[a-z]{1,3}", right):
            model_tokens.add(f"{left}{right}")

    # Handle compact alphanumeric identifiers such as S25FE.
    for token in tokens:
        compact_match = re.fullmatch(r"([a-z]+\d+)([a-z]{1,3})", token)
        if compact_match:
            model_tokens.add(compact_match.group(1))
            model_tokens.add(token)

    return model_tokens


def match_listing_to_product(
    product: Product,
    listing: MarketplaceListing,
) -> dict[str, Any]:
    """
    Compare a marketplace listing with a canonical product.

    Returns:
        status: exact, possible, or unmatched
        confidence: score from 0 to 100
        reasons: explanations for the decision
    """
    reasons = []
    score = 0

    product_title = normalize_text(product.title)
    listing_title = normalize_text(listing.title)
    product_tokens = set(product_title.split())
    listing_tokens = set(listing_title.split())

    product_compact = normalize_compact(product.title)
    listing_compact = normalize_compact(listing.title)

    # 1. Brand verification
    if product.brand:
        brand = normalize_text(product.brand)
        if not brand or brand not in listing_tokens:
            return {
                "status": MatchStatus.UNMATCHED.value,
                "confidence": 0,
                "reasons": ["Brand does not match."],
            }
        score += 20
        reasons.append("Brand matches.")

    # 2. Protect against different product models.
    product_models = _extract_model_tokens(product.title)
    listing_models = _extract_model_tokens(listing.title)

    if product_models:
        if not listing_models:
            return {
                "status": MatchStatus.UNMATCHED.value,
                "confidence": score,
                "reasons": ["Product model could not be verified."],
            }

        # A suffix (for example FE) is significant when present in the
        # canonical product title.
        significant_product_models = {
            model for model in product_models
            if re.fullmatch(r"[a-z]+\d+[a-z]+", model)
        }
        comparable_product_models = (
            significant_product_models
            or product_models
        )
        if not comparable_product_models.issubset(listing_models):
            return {
                "status": MatchStatus.UNMATCHED.value,
                "confidence": score,
                "reasons": [
                    "Product model mismatch: "
                    f"expected {', '.join(sorted(comparable_product_models))}, "
                    f"found {', '.join(sorted(listing_models))}."
                ],
            }

        score += 15
        reasons.append("Product model matches.")

    # 3. Product name verification
    matching_tokens = product_tokens.intersection(listing_tokens)
    if product_compact and product_compact in listing_compact:
        score += 40
        reasons.append("Product name matches, including formatting variations.")
    elif product_tokens and len(matching_tokens) / len(product_tokens) >= 0.70:
        score += 20
        reasons.append("Product name partially matches.")
    else:
        return {
            "status": MatchStatus.UNMATCHED.value,
            "confidence": score,
            "reasons": ["Product name does not match sufficiently."],
        }

    # 4. Model number verification.
    # Canonical model numbers corroborate a match when they appear in a
    # listing, but sample/live listings may omit an internal SKU/model number.
    if product.model_number:
        model = normalize_compact(product.model_number)
        if model and model in listing_compact:
            score += 15
            reasons.append("Model number matches.")

    # 5. Variant verification
    specifications = get_product_specifications(product)
    variant_verified = True
    variant_checked = False

    for specification, expected in specifications.items():
        if not expected:
            continue

        variant_checked = True
        actual = (
            extract_storage(listing.title)
            if specification == "storage"
            else extract_ram(listing.title)
        )

        if actual == expected:
            score += 10
            reasons.append(f"{specification.title()} matches.")
        elif actual is None:
            variant_verified = False
            reasons.append(f"{specification.title()} could not be verified.")
        else:
            return {
                "status": MatchStatus.UNMATCHED.value,
                "confidence": min(score, 100),
                "reasons": [
                    f"{specification.title()} mismatch: "
                    f"expected {expected}, found {actual}."
                ],
            }

    # 6. Final classification
    if score >= 60 and (variant_verified or not variant_checked):
        status = MatchStatus.EXACT
    elif score >= 40:
        status = MatchStatus.POSSIBLE
    else:
        status = MatchStatus.UNMATCHED

    return {
        "status": status.value,
        "confidence": min(score, 100),
        "reasons": reasons,
    }
