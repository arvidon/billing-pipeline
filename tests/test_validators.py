from decimal import Decimal

from app.ingest.validators import amount_context_score, validate_amount_candidate


def test_amount_validator_rejects_postal_codes():
    result = validate_amount_candidate(
        Decimal("5240"),
        context="STE 1000 Nashville TN 37203-5240",
        raw_value="5,240",
    )

    assert not result.accepted
    assert "postal_code_pattern" in result.reasons


def test_amount_validator_rejects_event_ids():
    result = validate_amount_candidate(
        Decimal("81523009"),
        context="Event ID 81523009 Security XS0989394589",
        raw_value="81523009",
    )

    assert not result.accepted
    assert "near_event_id_label" in result.reasons


def test_amount_context_scoring():
    assert amount_context_score("Principal Amount 2,000,000") > 0
    assert amount_context_score("Event ID 81523009") < 0
