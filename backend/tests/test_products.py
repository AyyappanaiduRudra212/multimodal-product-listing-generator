import io
import pytest

from PIL import Image
from fastapi.testclient import TestClient

from app.main import app
from app.api import products


client = TestClient(app)


def create_test_image():
    image = Image.new("RGB", (100, 100), color="blue")
    image_bytes = io.BytesIO()
    image.save(image_bytes, format="JPEG")
    image_bytes.seek(0)
    return image_bytes


@pytest.fixture
def mock_claude_service(monkeypatch):

    monkeypatch.setattr(
        products.claude_service,
        "analyze_product_image",
        lambda **kwargs: {
            "product_category": "Water bottle",
            "visible_colour": ["Silver"],
            "material_appearance": "Brushed metallic finish",
            "product_form": "Cylindrical bottle",
            "visible_features": ["Metal cap"],
            "seller_specifications": kwargs["specifications"],
            "visual_confidence": "medium"
        }
    )

    monkeypatch.setattr(
        products.claude_service,
        "generate_product_listing",
        lambda **kwargs: {
            "product_title": "Silver Stainless Steel Water Bottle",
            "short_description": "A stylish silver water bottle.",
            "product_description": "A silver stainless steel water bottle.",
            "bullet_points": ["Silver finish", "Cylindrical design"],
            "seo_keywords": ["water bottle", "silver bottle"],
            "meta_description": "Silver water bottle.",
            "brand_voice": kwargs.get("brand_voice", "Professional")
        }
    )

    monkeypatch.setattr(
        products.claude_service,
        "generate_catalogue_attributes",
        lambda **kwargs: {
            "category": "Drinkware",
            "colour": ["Silver"],
            "material": "Stainless steel",
            "product_form": "Cylindrical bottle",
            "visible_features": ["Metal cap"],
            "product_type": "Water bottle",
            "attribute_sources": {}
        }
    )


def test_product_image_upload(
    monkeypatch,
    tmp_path,
    mock_claude_service
):

    monkeypatch.setattr(
        "app.services.image_service.UPLOAD_DIRECTORY",
        tmp_path
    )

    response = client.post(
        "/api/v1/products/upload",
        data={
            "sku": "TEST-1001",
            "specification_1": "Stainless steel",
            "specification_2": "Silver",
            "specification_3": "Water bottle"
        },
        files={
            "image": (
                "test.jpg",
                create_test_image(),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["sku"] == "TEST-1001"
    assert result["status"] == "uploaded"
    assert "gemini_analysis" in result
    assert "generated_listing" in result
    assert "catalogue_attributes" in result
    assert "claim_validation" in result


def test_invalid_image_upload():

    response = client.post(
        "/api/v1/products/upload",
        data={
            "sku": "TEST-1002",
            "specification_1": "Steel",
            "specification_2": "Silver",
            "specification_3": "Bottle"
        },
        files={
            "image": (
                "invalid.jpg",
                b"not-an-image",
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 400


def test_batch_product_upload_success(
    monkeypatch,
    tmp_path,
    mock_claude_service
):

    monkeypatch.setattr(
        "app.services.image_service.UPLOAD_DIRECTORY",
        tmp_path
    )

    products_data = [
        {
            "sku": "BATCH-001",
            "specification_1": "Stainless steel",
            "specification_2": "Silver",
            "specification_3": "Water bottle"
        },
        {
            "sku": "BATCH-002",
            "specification_1": "Plastic",
            "specification_2": "Blue",
            "specification_3": "Storage bottle"
        }
    ]

    import json

    image_one = create_test_image()
    image_two = create_test_image()

    response = client.post(
        "/api/v1/products/batch-upload",
        data={
            "products": json.dumps(products_data)
        },
        files=[
            ("images", ("one.jpg", image_one, "image/jpeg")),
            ("images", ("two.jpg", image_two, "image/jpeg"))
        ]
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_products"] == 2
    assert result["successful_products"] == 2
    assert result["failed_products"] == 0


def test_batch_continues_after_product_failure(
    monkeypatch,
    tmp_path,
    mock_claude_service
):

    monkeypatch.setattr(
        "app.services.image_service.UPLOAD_DIRECTORY",
        tmp_path
    )

    products_data = [
        {
            "sku": "BATCH-003",
            "specification_1": "Steel",
            "specification_2": "Silver",
            "specification_3": "Bottle"
        },
        {
            "sku": "BATCH-004",
            "specification_1": "Plastic",
            "specification_2": "Blue",
            "specification_3": "Bottle"
        }
    ]

    import json

    response = client.post(
        "/api/v1/products/batch-upload",
        data={
            "products": json.dumps(products_data)
        },
        files=[
            ("images", ("valid.jpg", create_test_image(), "image/jpeg")),
            ("images", ("invalid.jpg", b"invalid-image", "image/jpeg"))
        ]
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_products"] == 2
    assert result["successful_products"] == 1
    assert result["failed_products"] == 1



def test_batch_product_upload_50_products(
    monkeypatch,
    tmp_path,
    mock_claude_service
):

    import json

    monkeypatch.setattr(
        "app.services.image_service.UPLOAD_DIRECTORY",
        tmp_path
    )

    products_data = [
        {
            "sku": f"BATCH-50-{i:03d}",
            "specification_1": "Stainless steel",
            "specification_2": "Silver",
            "specification_3": "Water bottle",
            "brand_voice": "Professional"
        }
        for i in range(1, 51)
    ]

    files = [
        (
            "images",
            (
                f"product-{i:03d}.jpg",
                create_test_image(),
                "image/jpeg"
            )
        )
        for i in range(1, 51)
    ]

    response = client.post(
        "/api/v1/products/batch-upload",
        data={
            "products": json.dumps(products_data)
        },
        files=files
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_products"] == 50
    assert result["successful_products"] == 50
    assert result["failed_products"] == 0
    assert len(result["results"]) == 50

    assert all(
        product["status"] == "success"
        for product in result["results"]
    )

    assert len({
        product["sku"]
        for product in result["results"]
    }) == 50
