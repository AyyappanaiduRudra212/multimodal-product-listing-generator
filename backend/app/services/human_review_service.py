
import logging
from datetime import datetime, timezone


logger = logging.getLogger(__name__)


class HumanReviewService:
    """
    Manages human review decisions for generated product listings.
    """

    def __init__(self):
        # Temporary in-memory review storage
        self.reviews = {}

    def submit_for_review(
        self,
        sku: str,
        generated_listing: dict,
        claim_validation: dict
    ):

        requires_review = claim_validation.get(
            "requires_human_review",
            False
        )

        review_status = (
            "pending"
            if requires_review
            else "not_required"
        )

        review_record = {
            "sku": sku,
            "generated_listing": generated_listing,
            "claim_validation": claim_validation,
            "review_status": review_status,
            "reviewer_comment": "",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "reviewed_at": None
        }

        self.reviews[sku] = review_record

        logger.info(
            "Human review record created for SKU %s with status %s",
            sku,
            review_status
        )

        return review_record

    def get_review(self, sku: str):

        return self.reviews.get(sku)

    def get_pending_reviews(self):

        return [
            review
            for review in self.reviews.values()
            if review["review_status"] == "pending"
        ]

    def get_all_reviews(self):

        return list(self.reviews.values())

    def update_review(
        self,
        sku: str,
        decision: str,
        reviewer_comment: str = ""
    ):

        if sku not in self.reviews:
            raise ValueError("Review record not found for this SKU.")

        if decision not in {"approved", "rejected"}:
            raise ValueError(
                "Decision must be approved or rejected."
            )

        review = self.reviews[sku]

        if review["review_status"] != "pending":
            raise ValueError(
                "Only pending reviews can be updated."
            )

        review["review_status"] = decision
        review["reviewer_comment"] = reviewer_comment
        review["reviewed_at"] = datetime.now(timezone.utc).isoformat()

        logger.info(
            "SKU %s review decision updated to %s",
            sku,
            decision
        )

        return review
