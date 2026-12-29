
import os
import json
import base64
import logging
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from app.services.cost_tracking_service import CostTrackingService


# Load environment variables
BACKEND_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_ROOT / ".env")

logger = logging.getLogger(__name__)


class ClaudeVisionService:
    """
    Uses Anthropic Claude for product image analysis,
    product listing generation and catalogue attributes.
    """

    def __init__(self):

        api_key = os.getenv("ANTHROPIC_API_KEY")

        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY is missing.")

        self.model = os.getenv(
            "ANTHROPIC_MODEL",
            "claude-haiku-5-5"
        )

        self.client = anthropic.Anthropic(
            api_key=api_key
        )

        self.cost_tracker = CostTrackingService()

    def _generate_content(
        self,
        prompt: str,
        sku: str,
        image_bytes: bytes = None,
        mime_type: str = "image/jpeg"
    ):

        content = []

        if image_bytes:

            encoded_image = base64.b64encode(
                image_bytes
            ).decode("utf-8")

            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": mime_type,
                    "data": encoded_image
                }
            })

        content.append({
            "type": "text",
            "text": prompt
        })

        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": content
                }
            ]
        )

        usage = response.usage

        self.cost_tracker.record_usage(
            sku=sku,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            provider="anthropic"
        )

        response_text = "".join(
            block.text
            for block in response.content
            if block.type == "text"
        )

        if not response_text:
            raise ValueError(
                "Claude returned an empty response."
            )

        return response_text

    @staticmethod
    def _parse_json_response(response_text: str) -> dict:

        cleaned = response_text.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[-1]

            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]

            cleaned = cleaned.strip()

        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError as error:
            raise ValueError(
                "Claude returned invalid JSON."
            ) from error

        if not isinstance(result, dict):
            raise ValueError(
                "Claude response must be a JSON object."
            )

        return result

    def analyze_product_image(
        self,
        image_bytes: bytes,
        specifications: dict,
        sku: str,
        mime_type: str = "image/jpeg"
    ):

        prompt = f"""
You are a professional ecommerce product image analyst.

Analyze the supplied product image.

Seller-provided specifications:
{json.dumps(specifications)}

Extract:
1. Product category
2. Visible colour
3. Material appearance
4. Product form
5. Visible features

Rules:
- Describe only visually observable details.
- Never invent product specifications.
- Do not claim certifications or performance.
- Do not treat seller claims as visually verified.
- Use unknown when information is unavailable.
- Distinguish visual observations from seller-provided data.

Return only valid JSON:

{{
    "product_category": "",
    "visible_colour": [],
    "material_appearance": "",
    "product_form": "",
    "visible_features": [],
    "seller_specifications": {{}},
    "visual_confidence": "medium"
}}
"""

        response = self._generate_content(
            prompt=prompt,
            sku=sku,
            image_bytes=image_bytes,
            mime_type=mime_type
        )

        return self._parse_json_response(response)

    def generate_product_listing(
        self,
        gemini_analysis: dict,
        specifications: dict,
        sku: str,
        brand_voice: str = "Professional"
    ):

        prompt = f"""
You are an expert ecommerce product copywriter.

Generate a product listing using the supplied information.

PRODUCT IMAGE ANALYSIS:
{json.dumps(gemini_analysis)}

SELLER-PROVIDED SPECIFICATIONS:
{json.dumps(specifications)}

REQUIRED BRAND VOICE:
{brand_voice}

Requirements:
- Follow the requested brand voice.
- Write engaging ecommerce content.
- Use only supplied product information.
- Never invent features or specifications.
- Never invent certifications, guarantees or performance.
- Do not add unsupported claims.

Return only valid JSON:

{{
    "product_title": "",
    "short_description": "",
    "product_description": "",
    "bullet_points": [],
    "seo_keywords": [],
    "meta_description": "",
    "brand_voice": "{brand_voice}"
}}
"""

        response = self._generate_content(
            prompt=prompt,
            sku=sku
        )

        return self._parse_json_response(response)

    def generate_catalogue_attributes(
        self,
        gemini_analysis: dict,
        specifications: dict,
        sku: str
    ):

        prompt = f"""
You are an ecommerce product catalogue specialist.

Extract structured catalogue attributes.

IMAGE ANALYSIS:
{json.dumps(gemini_analysis)}

SELLER SPECIFICATIONS:
{json.dumps(specifications)}

Rules:
- Never invent product information.
- Distinguish seller-provided data from visual observations.
- Do not treat appearance as proof of material.
- Use unknown when information is unavailable.
- Do not invent dimensions, capacity, weight or certifications.

Return only valid JSON:

{{
    "category": "",
    "colour": [],
    "material": "",
    "product_form": "",
    "visible_features": [],
    "product_type": "",
    "attribute_sources": {{
        "category": "",
        "colour": "",
        "material": "",
        "product_form": "",
        "visible_features": [],
        "product_type": ""
    }}
}}
"""

        response = self._generate_content(
            prompt=prompt,
            sku=sku
        )

        return self._parse_json_response(response)

    def get_product_cost(self, sku: str) -> dict:
        return self.cost_tracker.get_product_summary(sku)
