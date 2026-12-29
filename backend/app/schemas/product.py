
from pydantic import BaseModel, Field
from typing import Any


class ProductUploadResponse(BaseModel):
    sku: str

    specification_1: str
    specification_2: str
    specification_3: str

    original_filename: str
    stored_filename: str
    image_format: str
    image_width: int
    image_height: int
    image_size_bytes: int

    # Gemini Vision analysis
    gemini_analysis: dict[str, Any] = Field(default_factory=dict)

    # AI-generated product listing
    generated_listing: dict[str, Any] = Field(default_factory=dict)

    # Structured catalogue attributes
    catalogue_attributes: dict[str, Any] = Field(default_factory=dict)

    # Claim guardrail validation
    claim_validation: dict[str, Any] = Field(default_factory=dict)

    cost_tracking: dict = Field(default_factory=dict)

    human_review: dict = Field(default_factory=dict)

    

    

    status: str
    message: str


class BatchProductResult(BaseModel):
    sku: str
    status: str
    message: str

    # Complete product details when processing succeeds
    product: ProductUploadResponse | None = None


class BatchUploadResponse(BaseModel):
    total_products: int
    successful_products: int
    failed_products: int

    # Individual results for every submitted SKU
    results: list[BatchProductResult] = Field(default_factory=list)
