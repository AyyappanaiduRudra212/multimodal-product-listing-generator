
from pathlib import Path
from io import BytesIO
from uuid import uuid4

from PIL import Image, UnidentifiedImageError


# Project root: multimodal-product-listing-generator
PROJECT_ROOT = Path(__file__).resolve().parents[3]

UPLOAD_DIRECTORY = PROJECT_ROOT / "data" / "uploads"

MAX_IMAGE_SIZE = 5 * 1024 * 1024

ALLOWED_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp"
}


def validate_and_save_image(image_bytes: bytes):

    if not image_bytes:
        raise ValueError("Uploaded image is empty.")

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise ValueError("Image size must not exceed 5 MB.")

    try:
        image = Image.open(BytesIO(image_bytes))

        image.verify()

        image = Image.open(BytesIO(image_bytes))

        image_format = image.format

        if image_format not in ALLOWED_FORMATS:
            raise ValueError(
                "Only JPEG, PNG and WEBP images are supported."
            )

        width, height = image.size

        if width <= 0 or height <= 0:
            raise ValueError("Invalid image dimensions.")

        if width * height > 20_000_000:
            raise ValueError(
                "Image dimensions exceed the allowed limit."
            )

    except (UnidentifiedImageError, OSError):
        raise ValueError("Uploaded file is not a valid image.")

    UPLOAD_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    stored_filename = (
        f"{uuid4().hex}{ALLOWED_FORMATS[image_format]}"
    )

    file_path = UPLOAD_DIRECTORY / stored_filename

    file_path.write_bytes(image_bytes)

    return {
        "stored_filename": stored_filename,
        "image_format": image_format,
        "image_width": width,
        "image_height": height,
        "image_size_bytes": len(image_bytes)
    }
