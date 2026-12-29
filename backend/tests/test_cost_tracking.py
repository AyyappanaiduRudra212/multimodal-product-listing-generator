
import pytest

from app.services.cost_tracking_service import CostTrackingService


def test_record_product_token_usage(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_INPUT_PRICE_PER_MILLION",
        "1.0"
    )

    monkeypatch.setenv(
        "GEMINI_OUTPUT_PRICE_PER_MILLION",
        "2.0"
    )

    service = CostTrackingService()

    result = service.record_usage(
        sku="TEST-1001",
        input_tokens=1000,
        output_tokens=500,
        provider="gemini"
    )

    assert result["sku"] == "TEST-1001"
    assert result["input_tokens"] == 1000
    assert result["output_tokens"] == 500
    assert result["total_tokens"] == 1500
    assert result["estimated_cost"] == 0.002


def test_multiple_requests_accumulate_usage(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_INPUT_PRICE_PER_MILLION",
        "1.0"
    )

    monkeypatch.setenv(
        "GEMINI_OUTPUT_PRICE_PER_MILLION",
        "2.0"
    )

    service = CostTrackingService()

    service.record_usage(
        "TEST-1001", 1000, 500, provider="gemini"
    )

    service.record_usage(
        "TEST-1001", 2000, 1000, provider="gemini"
    )

    result = service.get_product_summary("TEST-1001")

    assert result["input_tokens"] == 3000
    assert result["output_tokens"] == 1500
    assert result["total_tokens"] == 4500
    assert result["requests"] == 2
    assert result["estimated_cost"] == 0.006


def test_batch_usage_summary(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_INPUT_PRICE_PER_MILLION",
        "1.0"
    )

    monkeypatch.setenv(
        "GEMINI_OUTPUT_PRICE_PER_MILLION",
        "2.0"
    )

    service = CostTrackingService()

    service.record_usage(
        "SKU-001", 1000, 500, provider="gemini"
    )

    service.record_usage(
        "SKU-002", 2000, 1000, provider="gemini"
    )

    result = service.get_batch_summary()

    assert result["total_products"] == 2
    assert result["total_requests"] == 2
    assert result["total_input_tokens"] == 3000
    assert result["total_output_tokens"] == 1500
    assert result["total_tokens"] == 4500
    assert result["estimated_total_cost"] == 0.006


def test_unknown_product_returns_zero_usage():

    service = CostTrackingService()

    result = service.get_product_summary("UNKNOWN-SKU")

    assert result["input_tokens"] == 0
    assert result["output_tokens"] == 0
    assert result["total_tokens"] == 0
    assert result["requests"] == 0
    assert result["estimated_cost"] == 0.0


def test_negative_token_usage_is_rejected():

    service = CostTrackingService()

    with pytest.raises(ValueError):
        service.record_usage(
            sku="TEST-1001",
            input_tokens=-100,
            output_tokens=50,
            provider="gemini"
        )


def test_reset_clears_usage():

    service = CostTrackingService()

    service.record_usage(
        sku="TEST-1001",
        input_tokens=1000,
        output_tokens=500,
        provider="gemini"
    )

    service.reset()

    result = service.get_batch_summary()

    assert result["total_products"] == 0
    assert result["total_requests"] == 0
    assert result["total_tokens"] == 0
    assert result["estimated_total_cost"] == 0.0
