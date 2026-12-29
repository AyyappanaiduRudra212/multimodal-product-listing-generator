
import json
from pathlib import Path

from app.services.gemini_service import GeminiVisionService

image_path = (
    Path("..")
    / "data"
    / "uploads"
    / "eb07786e969744cf8d175d152778f40f.jpg"
)

if not image_path.exists():
    raise FileNotFoundError(
        f"Bottle image not found: {image_path.resolve()}"
    )

image_bytes = image_path.read_bytes()

service = GeminiVisionService()

specifications = {
    "specification_1": "Stainless steel",
    "specification_2": "Silver colour",
    "specification_3": "Kitchen water bottle"
}

result = service.analyze_product_image(
    image_bytes=image_bytes,
    specifications=specifications
)

print("\nGEMINI VISION RESULT:")
print(json.dumps(result, indent=4))
