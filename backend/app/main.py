
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.products import router as products_router


app = FastAPI(
    title="Multimodal Product Listing Generator",
    description=(
        "AI-powered product listing generation "
        "using multimodal vision and generative AI."
    ),
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(products_router)


@app.get("/")
async def root():
    return {
        "project": "Multimodal Product Listing Generator",
        "message": "Backend is running successfully",
        "version": "1.0.0",
        "status": "active"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "product-listing-backend"
    }


@app.get("/api/v1")
async def api_information():
    return {
        "application": "Multimodal Product Listing Generator",
        "modules": [
            "Product Image Analysis",
            "Brand Voice Generation",
            "SEO Content Generation",
            "Catalogue Attribute Validation",
            "Claim Guardrails",
            "Batch Processing",
            "Cost Tracking",
            "Human Review"
        ],
        "status": "under development"
    }
