
from app.services.claim_guardrail_service import ClaimGuardrailService


def test_listing_passes_without_restricted_claims():

    service = ClaimGuardrailService()

    generated_listing = {
        "product_title": "Blue Steel Water Bottle",
        "short_description": "A practical bottle for everyday use.",
        "product_description": "A blue bottle with a cylindrical design.",
        "bullet_points": [
            "Blue colour",
            "Steel body"
        ],
        "meta_description": "Explore this blue water bottle."
    }

    specifications = {
        "specification_1": "Steel",
        "specification_2": "Blue",
        "specification_3": "Water bottle"
    }

    result = service.validate_listing(
        generated_listing,
        specifications
    )

    assert result["is_valid"] is True
    assert result["requires_human_review"] is False
    assert result["detected_claims"] == []


def test_listing_detects_restricted_claims():

    service = ClaimGuardrailService()

    generated_listing = {
        "product_title": "Certified Leakproof Water Bottle",
        "short_description": "A waterproof bottle.",
        "product_description": "Guaranteed protection against leaks.",
        "bullet_points": [
            "BPA-free material",
            "Lifetime warranty"
        ],
        "meta_description": "Certified water bottle."
    }

    specifications = {
        "specification_1": "Steel",
        "specification_2": "Blue",
        "specification_3": "Water bottle"
    }

    result = service.validate_listing(
        generated_listing,
        specifications
    )

    assert result["is_valid"] is False
    assert result["requires_human_review"] is True
    assert len(result["detected_claims"]) > 0


def test_listing_detects_claims_in_bullet_points():

    service = ClaimGuardrailService()

    generated_listing = {
        "product_title": "Steel Bottle",
        "short_description": "A simple bottle.",
        "product_description": "Designed for everyday use.",
        "bullet_points": [
            "Rustproof finish"
        ],
        "meta_description": "Steel bottle."
    }

    result = service.validate_listing(
        generated_listing,
        {}
    )

    assert result["is_valid"] is False
    assert result["requires_human_review"] is True


def test_listing_detects_restricted_claim_in_seller_specifications():

    service = ClaimGuardrailService()

    generated_listing = {
        "product_title": "Steel Water Bottle",
        "short_description": "A practical bottle.",
        "product_description": "Designed for everyday use.",
        "bullet_points": [
            "Steel body",
            "Blue colour"
        ],
        "meta_description": "Steel water bottle."
    }

    specifications = {
        "specification_1": "Stainless steel",
        "specification_2": "Blue",
        "specification_3": "FDA-approved"
    }

    result = service.validate_listing(
        generated_listing,
        specifications
    )

    assert result["is_valid"] is False
    assert result["requires_human_review"] is True
    assert len(result["detected_claims"]) > 0
    assert any(
        claim["source"] == "seller_specification"
        for claim in result["detected_claims"]
    )
