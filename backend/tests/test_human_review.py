
import pytest

from app.services.human_review_service import HumanReviewService


def test_product_without_claims_does_not_require_review():
    service = HumanReviewService()

    result = service.submit_for_review(
        sku="HR-001",
        generated_listing={"product_title": "Water Bottle"},
        claim_validation={"requires_human_review": False}
    )

    assert result["review_status"] == "not_required"


def test_product_with_restricted_claim_requires_review():
    service = HumanReviewService()

    result = service.submit_for_review(
        sku="HR-002",
        generated_listing={"product_title": "Water Bottle"},
        claim_validation={"requires_human_review": True}
    )

    assert result["review_status"] == "pending"


def test_approve_pending_review():
    service = HumanReviewService()

    service.submit_for_review(
        sku="HR-003",
        generated_listing={"product_title": "Bottle"},
        claim_validation={"requires_human_review": True}
    )

    result = service.update_review(
        sku="HR-003",
        decision="approved",
        reviewer_comment="Reviewed and approved."
    )

    assert result["review_status"] == "approved"
    assert result["reviewer_comment"] == "Reviewed and approved."
    assert result["reviewed_at"] is not None


def test_reject_pending_review():
    service = HumanReviewService()

    service.submit_for_review(
        sku="HR-004",
        generated_listing={"product_title": "Bottle"},
        claim_validation={"requires_human_review": True}
    )

    result = service.update_review(
        sku="HR-004",
        decision="rejected",
        reviewer_comment="Unsupported product claim."
    )

    assert result["review_status"] == "rejected"


def test_invalid_review_decision_is_rejected():
    service = HumanReviewService()

    service.submit_for_review(
        sku="HR-005",
        generated_listing={},
        claim_validation={"requires_human_review": True}
    )

    with pytest.raises(ValueError):
        service.update_review(
            sku="HR-005",
            decision="invalid"
        )


def test_completed_review_cannot_be_updated_again():
    service = HumanReviewService()

    service.submit_for_review(
        sku="HR-006",
        generated_listing={},
        claim_validation={"requires_human_review": True}
    )

    service.update_review(
        sku="HR-006",
        decision="approved"
    )

    with pytest.raises(ValueError):
        service.update_review(
            sku="HR-006",
            decision="rejected"
        )


def test_unknown_sku_cannot_be_reviewed():
    service = HumanReviewService()

    with pytest.raises(ValueError):
        service.update_review(
            sku="UNKNOWN-001",
            decision="approved"
        )
