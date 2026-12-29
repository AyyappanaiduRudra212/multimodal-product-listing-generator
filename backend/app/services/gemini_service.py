
import os
import json
import time
import logging
import base64
from pathlib import Path

from dotenv import load_dotenv
from anthropic import Anthropic

from google import genai
from google.genai import types

from app.services.cost_tracking_service import CostTrackingService


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

BACKEND_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_ROOT / ".env")

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3

RETRYABLE_STATUS_CODES = {
    429, 500, 502, 503, 504
}

MIME_TYPES = {
    "image/jpeg": "image/jpeg",
    "image/png": "image/png",
    "image/webp": "image/webp"
}


class GeminiVisionService:
    """
    AI service supporting Anthropic Claude and Google Gemini.

    Claude is the default provider.
    Gemini remains available as an alternative.
    """

    def __init__(self):

        self.provider = os.getenv(
            "AI_PROVIDER",
            "anthropic"
        ).strip().lower()

        self.claude_model = os.getenv(
            "ANTHROPIC_MODEL",
            "claude-haiku-5-5"
        ).strip()

        self.gemini_model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.8-flash"
        ).strip()

        self.claude_client = None
        self.gemini_client = None

        if self.provider == "anthropic":

            api_key = os.getenv("ANTHROPIC_API_KEY")

            if not api_key:
                raise ValueError(
                    "ANTHROPIC_API_KEY is missing."
                )

            self.claude_client = Anthropic(
                api_key=api_key
            )

        elif self.provider == "gemini":

            api_key = os.getenv("GEMINI_API_KEY")

            if not api_key:
                raise ValueError(
                    "GEMINI_API_KEY is missing."
                )

            self.gemini_client = genai.Client(
                api_key=api_key
            )

        else:
            raise ValueError(
                "AI_PROVIDER must be anthropic or gemini."
            )

        self.cost_tracker = CostTrackingService()

    # ==========================================
    # SHARED CLAUDE REQUEST WITH RETRIES
    # ==========================================

    def _generate_claude_with_retry(
        self,
        contents,
        sku: str,
        max_tokens: int = 2000
    ):

        for attempt in range(1, MAX_ATTEMPTS + 1):

            try:

                response = self.claude_client.messages.create(
                    model=self.claude_model,
                    max_tokens=max_tokens,
                    messages=[
                        {
                            "role": "user",
                            "content": contents
                        }
                    ]
                )

                input_tokens = (
                    response.usage.input_tokens or 0
                )

                output_tokens = (
                    response.usage.output_tokens or 0
                )

                self.cost_tracker.record_usage(
                    sku=sku,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens
                )

                text_parts = [
                    block.text
                    for block in response.content
                    if block.type == "text"
                ]

                return "\n".join(text_parts)

            except Exception as error:

                status_code = getattr(
                    error,
                    "status_code",
                    getattr(error, "code", None)
                )

                if (
                    status_code not in RETRYABLE_STATUS_CODES
                    or attempt == MAX_ATTEMPTS
                ):

                    logger.exception(
                        "Claude request failed on attempt %s.",
                        attempt
                    )

                    raise

                wait_seconds = 2 ** attempt

                logger.warning(
                    "Claude temporary error %s. "
                    "Retrying in %s seconds.",
                    status_code,
                    wait_seconds
                )

                time.sleep(wait_seconds)

    # ==========================================
    # SHARED GEMINI REQUEST WITH RETRIES
    # ==========================================

    def _generate_gemini_with_retry(
        self,
        contents,
        config,
        sku: str
    ):

        for attempt in range(1, MAX_ATTEMPTS + 1):

            try:

                response = self.gemini_client.models.generate_content(
                    model=self.gemini_model,
                    contents=contents,
                    config=config
                )

                usage = getattr(
                    response,
                    "usage_metadata",
                    None
                )

                if usage:

                    input_tokens = (
                        usage.prompt_token_count or 0
                    )

                    output_tokens = (
                        usage.candidates_token_count or 0
                    )

                    self.cost_tracker.record_usage(
                        sku=sku,
                        input_tokens=input_tokens,
                        output_tokens=output_tokens
                    )

                return response

            except Exception as error:

                status_code = getattr(
                    error,
                    "code",
                    getattr(error, "status_code", None)
                )

                if (
                    status_code not in RETRYABLE_STATUS_CODES
                    or attempt == MAX_ATTEMPTS
                ):

                    logger.exception(
                        "Gemini request failed on attempt %s.",
                        attempt
                    )

                    raise

                wait_seconds = 2 ** attempt

                logger.warning(
                    "Gemini temporary error %s. "
                    "Retrying in %s seconds.",
                    status_code,
                    wait_seconds
                )

                time.sleep(wait_seconds)

    # ==========================================
    # SHARED JSON RESPONSE PARSER
    # ==========================================

    @staticmethod
    def _parse_json_response(response_text):

        if not response_text:
            raise ValueError(
                "AI provider returned an empty response."
            )

        cleaned = response_text.strip()

        if cleaned.startswith("```"):

            cleaned = cleaned.replace(
                "```json",
                "",
                1
            )

            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]

            cleaned = cleaned.strip()

        try:
            result = json.loads(cleaned)

        except json.JSONDecodeError as error:

            logger.error(
                "AI provider returned invalid JSON: %s",
                error
            )

            raise ValueError(
                "AI provider returned invalid JSON."
            ) from error

        if not isinstance(result, dict):
            raise ValueError(
                "AI provider response must be a JSON object."
            )

        return result

    # ==========================================
    # 1. GEMINI VISION IMAGE ANALYSIS
    # ==========================================

    def analyze_product_image(
        self,
        image_bytes: bytes,
        specifications: dict,
        sku: str,
        mime_type: str = "image/jpeg"
    ):

        if mime_type not in MIME_TYPES:
            raise ValueError(
                "Only JPEG, PNG and WEBP images are supported."
            )

        prompt = f"""
        You are a professional ecommerce product image
        analysis assistant.

        Analyze the supplied product image.

        Seller supplied specifications:
        {json.dumps(specifications)}

        Extract:
        1. Product category
        2. Visible colour
        3. Material appearance
        4. Product form
        5. Visible features

        Rules:
        - Only describe visually observable details.
        - Never invent product specifications.
        - Do not claim certifications or performance.
        - Do not treat seller claims as visually verified.
        - If something cannot be identified, return unknown.
        - Distinguish observations from seller-provided data.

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

        if self.provider == "anthropic":

            image_base64 = base64.b64encode(
                image_bytes
            ).decode("utf-8")

            contents = [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": mime_type,
                        "data": image_base64
                    }
                },
                {
                    "type": "text",
                    "text": prompt
                }
            ]

            response_text = self._generate_claude_with_retry(
                contents=contents,
                sku=sku,
                max_tokens=2000
            )

        else:

            image_part = types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type
            )

            response = self._generate_gemini_with_retry(
                contents=[prompt, image_part],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2
                ),
                sku=sku
            )

            response_text = response.text

        return self._parse_json_response(response_text)

    # ==========================================
    # 2. BRAND VOICE PRODUCT LISTING GENERATION
    # ==========================================

    def generate_product_listing(
        self,
        gemini_analysis: dict,
        specifications: dict,
        sku: str,
        brand_voice: str = "Professional"
    ):

        prompt = f"""
        You are an expert ecommerce product copywriter.

        Generate a product listing using the supplied
        product information.

        VISUAL IMAGE ANALYSIS:
        {json.dumps(gemini_analysis)}

        SELLER-PROVIDED SPECIFICATIONS:
        {json.dumps(specifications)}

        REQUIRED BRAND VOICE:
        {brand_voice}

        Requirements:
        - Follow the requested brand voice.
        - Write clear, engaging ecommerce content.
        - Use only supplied product information.
        - Never invent product features or specifications.
        - Never invent certifications, guarantees or performance.
        - Do not present visual observations as verified specifications.
        - Do not add unsupported product claims.
        - Keep the listing suitable for an ecommerce catalogue.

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

        if self.provider == "anthropic":

            response_text = self._generate_claude_with_retry(
                contents=prompt,
                sku=sku,
                max_tokens=2500
            )

        else:

            response = self._generate_gemini_with_retry(
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.4
                ),
                sku=sku
            )

            response_text = response.text

        return self._parse_json_response(response_text)

    # ==========================================
    # 3. CATALOGUE ATTRIBUTE GENERATION
    # ==========================================

    def generate_catalogue_attributes(
        self,
        gemini_analysis: dict,
        specifications: dict,
        sku: str
    ):

        prompt = f"""
        You are an ecommerce product catalogue specialist.

        Extract structured catalogue attributes using
        the supplied product information.

        IMAGE ANALYSIS:
        {json.dumps(gemini_analysis)}

        SELLER SPECIFICATIONS:
        {json.dumps(specifications)}

        Generate these catalogue attributes:

        1. Product category
        2. Product colour
        3. Product material
        4. Product form
        5. Visible features
        6. Product type
        7. Attribute source

        RULES:
        - Never invent product information.
        - Use only image observations and seller specifications.
        - Clearly distinguish seller-provided data from visual observations.
        - Do not treat appearance as proof of material.
        - Return unknown when information is unavailable.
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

        if self.provider == "anthropic":

            response_text = self._generate_claude_with_retry(
                contents=prompt,
                sku=sku,
                max_tokens=2000
            )

        else:

            response = self._generate_gemini_with_retry(
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2
                ),
                sku=sku
            )

            response_text = response.text

        return self._parse_json_response(response_text)
