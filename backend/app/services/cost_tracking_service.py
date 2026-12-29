
import os
import math
from pathlib import Path
from collections import defaultdict

from dotenv import load_dotenv


# Automatically load the backend .env file.
BACKEND_DIRECTORY = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIRECTORY / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=False)


class CostTrackingService:
    """
    Tracks AI token usage and estimates API costs
    for individual products and batches.

    Supports Anthropic and Gemini providers.
    """

    def __init__(self, provider=None):
        self.provider = (
            provider or os.getenv("AI_PROVIDER", "gemini")
        ).strip().lower()

        if self.provider not in ("anthropic", "gemini"):
            raise ValueError(
                f"Unsupported AI provider: {self.provider}"
            )

        self.product_usage = defaultdict(
            lambda: {
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "estimated_cost": 0.0,
                "requests": 0
            }
        )

    def _get_prices(self, provider=None):
        selected_provider = (
            provider or self.provider
        ).strip().lower()

        if selected_provider == "anthropic":
            input_key = "ANTHROPIC_INPUT_PRICE_PER_MILLION"
            output_key = "ANTHROPIC_OUTPUT_PRICE_PER_MILLION"

        elif selected_provider == "gemini":
            input_key = "GEMINI_INPUT_PRICE_PER_MILLION"
            output_key = "GEMINI_OUTPUT_PRICE_PER_MILLION"

        else:
            raise ValueError(
                f"Unsupported AI provider: {selected_provider}"
            )

        try:
            input_price = float(os.getenv(input_key, "0"))
            output_price = float(os.getenv(output_key, "0"))
        except ValueError:
            raise ValueError(
                "API prices must be valid numbers."
            )

        if (
            not math.isfinite(input_price)
            or not math.isfinite(output_price)
        ):
            raise ValueError(
                "API prices must be finite numbers."
            )

        if input_price < 0 or output_price < 0:
            raise ValueError(
                "API prices cannot be negative."
            )

        return input_price, output_price

    def calculate_cost(
        self,
        input_tokens: int,
        output_tokens: int,
        provider: str = None
    ) -> float:

        if input_tokens < 0 or output_tokens < 0:
            raise ValueError(
                "Token counts cannot be negative."
            )

        input_price, output_price = self._get_prices(
            provider
        )

        input_cost = (
            input_tokens * input_price / 1_000_000
        )

        output_cost = (
            output_tokens * output_price / 1_000_000
        )

        return round(
            input_cost + output_cost,
            8
        )

    def record_usage(
        self,
        sku: str,
        input_tokens: int,
        output_tokens: int,
        provider: str = None
    ) -> dict:

        if input_tokens < 0 or output_tokens < 0:
            raise ValueError(
                "Token counts cannot be negative."
            )

        selected_provider = (
            provider or self.provider
        ).strip().lower()

        total_tokens = input_tokens + output_tokens

        estimated_cost = self.calculate_cost(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            provider=selected_provider
        )

        usage = self.product_usage[sku]

        usage["input_tokens"] += input_tokens
        usage["output_tokens"] += output_tokens
        usage["total_tokens"] += total_tokens
        usage["estimated_cost"] += estimated_cost
        usage["requests"] += 1

        return {
            "sku": sku,
            "provider": selected_provider,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "estimated_cost": estimated_cost
        }

    def get_product_summary(self, sku: str) -> dict:

        usage = self.product_usage.get(sku)

        if usage is None:
            return {
                "sku": sku,
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "estimated_cost": 0.0,
                "requests": 0
            }

        return {
            "sku": sku,
            **usage.copy(),
            "estimated_cost": round(
                usage["estimated_cost"],
                8
            )
        }

    def get_batch_summary(self) -> dict:

        input_tokens = sum(
            item["input_tokens"]
            for item in self.product_usage.values()
        )

        output_tokens = sum(
            item["output_tokens"]
            for item in self.product_usage.values()
        )

        total_cost = sum(
            item["estimated_cost"]
            for item in self.product_usage.values()
        )

        return {
            "provider": self.provider,
            "total_products": len(self.product_usage),
            "total_requests": sum(
                item["requests"]
                for item in self.product_usage.values()
            ),
            "total_input_tokens": input_tokens,
            "total_output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "estimated_total_cost": round(
                total_cost,
                8
            ),
            "product_usage": [
                self.get_product_summary(sku)
                for sku in self.product_usage
            ]
        }

    def reset(self):
        """Clear usage records."""
        self.product_usage.clear()
