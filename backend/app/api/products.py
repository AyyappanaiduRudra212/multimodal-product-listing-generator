
import json
import logging

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.schemas.product import (
    ProductUploadResponse,
    BatchProductResult,
    BatchUploadResponse
)

from app.services.image_service import validate_and_save_image
from app.services.claude_service import ClaudeVisionService
from app.services.claim_guardrail_service import ClaimGuardrailService
from app.services.human_review_service import HumanReviewService


router = APIRouter(
    prefix="/api/v1/products",
    tags=["Products"]
)

logger = logging.getLogger(__name__)

# AI service initialization
claude_service = ClaudeVisionService()
claim_guardrail_service = ClaimGuardrailService()
human_review_service = HumanReviewService()


MIME_TYPES = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp"
}


# ==========================================
# SHARED PRODUCT PROCESSING PIPELINE
# ==========================================

def process_product(
    sku: str,
    specification_1: str,
    specification_2: str,
    specification_3: str,
    brand_voice: str,
    image_bytes: bytes,
    filename: str
):
    """Run the complete Claude-powered product pipeline."""

    # Step 1: Validate and save image
    image_details = validate_and_save_image(image_bytes)

    mime_type = MIME_TYPES.get(
        image_details["image_format"]
    )

    if not mime_type:
        raise ValueError("Unsupported image format.")

    # Seller-provided specifications
    specifications = {
        "specification_1": specification_1,
        "specification_2": specification_2,
        "specification_3": specification_3
    }

    # Step 2: Claude Vision image analysis
    gemini_analysis = claude_service.analyze_product_image(
        image_bytes=image_bytes,
        specifications=specifications,
        sku=sku,
        mime_type=mime_type
    )

    # Step 3: Brand voice product listing generation
    generated_listing = claude_service.generate_product_listing(
        gemini_analysis=gemini_analysis,
        specifications=specifications,
        sku=sku,
        brand_voice=brand_voice
    )

    # Step 4: Structured catalogue attribute generation
    catalogue_attributes = claude_service.generate_catalogue_attributes(
        gemini_analysis=gemini_analysis,
        specifications=specifications,
        sku=sku
    )

    # Step 5: Claim guardrail validation
    claim_validation = claim_guardrail_service.validate_listing(
        generated_listing=generated_listing,
        specifications=specifications
    )

    # Step 6: Create human review record
    review_record = human_review_service.submit_for_review(
        sku=sku,
        generated_listing=generated_listing,
        claim_validation=claim_validation
    )

    # Step 7: Retrieve Claude token usage and cost
    cost_summary = claude_service.cost_tracker.get_product_summary(sku)

    # Step 8: Return complete product response
    return ProductUploadResponse(
        sku=sku,
        specification_1=specification_1,
        specification_2=specification_2,
        specification_3=specification_3,
        original_filename=filename,
        **image_details,
        gemini_analysis=gemini_analysis,
        generated_listing=generated_listing,
        catalogue_attributes=catalogue_attributes,
        claim_validation=claim_validation,
        cost_tracking=cost_summary,
        human_review=review_record,
        status="uploaded",
        message=(
            "Product image analyzed using Claude, listing generated, "
            "catalogue attributes extracted, claim validation completed, "
            "cost tracked, and human review status assigned."
        )
    )


# ==========================================
# SINGLE PRODUCT UPLOAD
# ==========================================

@router.post(
    "/upload",
    response_model=ProductUploadResponse
)
async def upload_product(
    sku: str = Form(..., min_length=2, max_length=50),
    specification_1: str = Form(..., min_length=1, max_length=500),
    specification_2: str = Form(..., min_length=1, max_length=500),
    specification_3: str = Form(..., min_length=1, max_length=500),
    brand_voice: str = Form(
        "Professional",
        min_length=2,
        max_length=100
    ),
    image: UploadFile = File(...)
):

    try:
        if not image.filename:
            raise ValueError("Image filename is required.")

        image_bytes = await image.read(
            5 * 1024 * 1024 + 1
        )

        return process_product(
            sku=sku,
            specification_1=specification_1,
            specification_2=specification_2,
            specification_3=specification_3,
            brand_voice=brand_voice,
            image_bytes=image_bytes,
            filename=image.filename
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        logger.exception(
            "Claude product image analysis or listing generation failed"
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "Claude product processing failed. "
                "Check backend terminal logs."
            )
        )

    finally:
        await image.close()


# ==========================================
# BATCH PRODUCT UPLOAD (UP TO 50 SKUs)
# ==========================================

@router.post(
    "/batch-upload",
    response_model=BatchUploadResponse
)
async def upload_products_batch(
    products: str = Form(
        ...,
        description="JSON array containing product specifications."
    ),
    images: list[UploadFile] = File(...)
):

    try:
        product_items = json.loads(products)

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Products must contain valid JSON."
        )

    if (
        not isinstance(product_items, list)
        or not 1 <= len(product_items) <= 50
    ):
        raise HTTPException(
            status_code=400,
            detail="Batch must contain between 1 and 50 products."
        )

    if len(images) != len(product_items):
        raise HTTPException(
            status_code=400,
            detail="The number of images must match the number of products."
        )

    # Validate all product entries before processing
    seen_skus = set()

    for item in product_items:

        if not isinstance(item, dict):
            raise HTTPException(
                status_code=400,
                detail="Each product entry must be a JSON object."
            )

        sku = item.get("sku")

        specifications = [
            item.get("specification_1"),
            item.get("specification_2"),
            item.get("specification_3")
        ]

        if (
            not isinstance(sku, str)
            or not 2 <= len(sku.strip()) <= 50
        ):
            raise HTTPException(
                status_code=400,
                detail="Every product must have a SKU between 2 and 50 characters."
            )

        if sku in seen_skus:
            raise HTTPException(
                status_code=400,
                detail=f"Duplicate SKU found: {sku}"
            )

        seen_skus.add(sku)

        for specification in specifications:

            if (
                not isinstance(specification, str)
                or not specification.strip()
                or len(specification) > 500
            ):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid specifications for SKU: {sku}"
                )

        brand_voice = item.get(
            "brand_voice",
            "Professional"
        )

        if (
            not isinstance(brand_voice, str)
            or not 2 <= len(brand_voice.strip()) <= 100
        ):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid brand voice for SKU: {sku}"
            )

    results = []
    successful_products = 0

    try:

        # Process each product independently
        for item, image in zip(product_items, images):

            sku = item["sku"]

            try:

                if not image.filename:
                    raise ValueError("Image filename is required.")

                image_bytes = await image.read(
                    5 * 1024 * 1024 + 1
                )

                product = process_product(
                    sku=sku,
                    specification_1=item["specification_1"],
                    specification_2=item["specification_2"],
                    specification_3=item["specification_3"],
                    brand_voice=item.get(
                        "brand_voice",
                        "Professional"
                    ),
                    image_bytes=image_bytes,
                    filename=image.filename
                )

                results.append(
                    BatchProductResult(
                        sku=sku,
                        status="success",
                        message="Product processed successfully.",
                        product=product
                    )
                )

                successful_products += 1

            except ValueError as error:

                results.append(
                    BatchProductResult(
                        sku=sku,
                        status="failed",
                        message=str(error)
                    )
                )

            except Exception:

                logger.exception(
                    "Claude batch processing failed for SKU %s",
                    sku
                )

                results.append(
                    BatchProductResult(
                        sku=sku,
                        status="failed",
                        message=(
                            "Product processing failed. "
                            "Check backend logs."
                        )
                    )
                )

        return BatchUploadResponse(
            total_products=len(product_items),
            successful_products=successful_products,
            failed_products=(
                len(product_items) - successful_products
            ),
            results=results
        )

    finally:

        for image in images:
            await image.close()


# ==========================================
# COST TRACKING SUMMARY
# ==========================================

@router.get("/cost-summary")
async def get_cost_summary():

    return claude_service.cost_tracker.get_batch_summary()


# ==========================================
# HUMAN REVIEW ENDPOINTS
# ==========================================

@router.get("/reviews")
async def get_all_reviews():

    return human_review_service.get_all_reviews()


@router.get("/reviews/pending")
async def get_pending_reviews():

    return human_review_service.get_pending_reviews()


@router.get("/reviews/{sku}")
async def get_product_review(sku: str):

    review = human_review_service.get_review(sku)

    if review is None:
        raise HTTPException(
            status_code=404,
            detail="Review record not found."
        )

    return review


@router.put("/reviews/{sku}")
async def update_product_review(
    sku: str,
    decision: str = Form(...),
    reviewer_comment: str = Form("")
):

    try:

        return human_review_service.update_review(
            sku=sku,
            decision=decision,
            reviewer_comment=reviewer_comment
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
