
import re


class ClaimGuardrailService:
    """
    Checks restricted claims in both seller specifications
    and AI-generated product listings.
    """

    RESTRICTED_CLAIM_PATTERNS = {
        "certification": (
            r"\b(FDA[\s-]*approved|CE[\s-]*certified|"
            r"certified|certification|BPA[\s-]*free)\b"
        ),
        "performance": (
            r"\b(leakproof|waterproof|shatterproof|"
            r"scratch[\s-]*proof|rustproof|unbreakable)\b"
        ),
        "guarantee": (
            r"\b(guaranteed|lifetime warranty|"
            r"money-back guarantee)\b"
        ),
        "health": (
            r"\b(health benefits|medical grade|therapeutic)\b"
        ),
    }

    def validate_listing(
        self,
        generated_listing: dict,
        specifications: dict
    ) -> dict:

        text_parts = [
            generated_listing.get("product_title", ""),
            generated_listing.get("short_description", ""),
            generated_listing.get("product_description", ""),
            generated_listing.get("meta_description", ""),
        ]

        text_parts.extend(
            generated_listing.get("bullet_points", [])
        )

        listing_text = " ".join(
            str(part) for part in text_parts
        )

        specification_text = " ".join(
            str(value)
            for value in specifications.values()
            if value is not None
        )

        unique_claims = {}

        for claim_type, pattern in self.RESTRICTED_CLAIM_PATTERNS.items():

            sources = {
                "generated_listing": listing_text,
                "seller_specification": specification_text
            }

            for source, text in sources.items():

                matches = re.finditer(
                    pattern,
                    text,
                    flags=re.IGNORECASE
                )

                for match in matches:

                    claim = match.group(0)
                    claim_key = (
                        claim_type,
                        source,
                        re.sub(r"\s+", " ", claim.lower()).strip()
                    )

                    if claim_key not in unique_claims:
                        unique_claims[claim_key] = {
                            "claim": claim,
                            "claim_type": claim_type,
                            "source": source,
                            "status": "requires_review",
                            "occurrences": 0
                        }

                    unique_claims[claim_key]["occurrences"] += 1

        detected_claims = list(unique_claims.values())

        requires_review = len(detected_claims) > 0

        return {
            "is_valid": not requires_review,
            "requires_human_review": requires_review,
            "detected_claims": detected_claims,
            "message": (
                "Listing passed basic claim checks."
                if not requires_review
                else (
                    "Restricted claims found in seller specifications "
                    "or generated listing. Human review required."
                )
            )
        }
