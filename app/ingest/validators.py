"""Deterministic validators and contextual scoring for evidence extraction."""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal


POSITIVE_AMOUNT_TERMS = (
    "nominal",
    "holding",
    "holdings",
    "position",
    "balance",
    "face amount",
    "principal amount",
    "quantity",
    "shares to be removed",
)
NEGATIVE_AMOUNT_TERMS = (
    "event id",
    "reference",
    "ref:",
    "ref no",
    "reference number",
    "account number",
    "account no",
    "postal code",
    "postcode",
    "zip code",
)
ADDRESS_TERMS = (
    "address",
    "avenue",
    "street",
    "road",
    "house",
    "cayman islands",
    "grand cayman",
    "london",
    "nashville",
    "brussels",
    "po box",
    "suite",
    "ste ",
)


@dataclass(frozen=True)
class AmountValidation:
    accepted: bool
    score_adjustment: Decimal
    reasons: tuple[str, ...]


def validate_amount_candidate(
    amount: Decimal,
    *,
    context: str,
    raw_value: str,
    minimum_nominal: Decimal = Decimal("100000"),
) -> AmountValidation:
    """Validate whether a nearby number is plausibly a nominal holding amount."""

    lowered = context.lower()
    raw_pattern = re.escape(raw_value.lower())
    reasons: list[str] = []
    score = Decimal("0")

    if amount < minimum_nominal:
        reasons.append("below_minimum_nominal")
    if _looks_like_postal_code(raw_value, amount):
        reasons.append("postal_code_pattern")
    if _contains_any(lowered, ADDRESS_TERMS) and amount < Decimal("100000"):
        reasons.append("near_address_keyword")
    if re.search(rf"(?:postal code|postcode|zip code)\s*[:#-]?\s*{raw_pattern}", lowered):
        reasons.append("near_postcode_label")
    if re.search(rf"(?:event id|event identifier)\s*[:#-]?\s*{raw_pattern}", lowered):
        reasons.append("near_event_id_label")
    if re.search(rf"(?:reference number|ref no|ref|reference)\s*[:#-]?\s*{raw_pattern}", lowered):
        reasons.append("near_reference_label")

    if _contains_any(lowered, POSITIVE_AMOUNT_TERMS):
        score += Decimal("0.15")
    if _contains_any(lowered, NEGATIVE_AMOUNT_TERMS):
        score -= Decimal("0.30")

    return AmountValidation(accepted=not reasons, score_adjustment=score, reasons=tuple(dict.fromkeys(reasons)))


def amount_context_score(context: str) -> Decimal:
    """Return confidence adjustment based on positive and negative amount context."""

    lowered = context.lower()
    score = Decimal("0")
    if _contains_any(lowered, POSITIVE_AMOUNT_TERMS):
        score += Decimal("0.15")
    if _contains_any(lowered, NEGATIVE_AMOUNT_TERMS):
        score -= Decimal("0.30")
    return score


def _looks_like_postal_code(raw_value: str, amount: Decimal) -> bool:
    compact = raw_value.replace(",", "").split(".")[0]
    return Decimal("1000") <= amount <= Decimal("99999") and 4 <= len(compact) <= 5


def _contains_any(text: str, terms: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{re.escape(term)}", text) for term in terms)
