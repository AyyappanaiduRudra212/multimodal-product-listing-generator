
import os
from pathlib import Path

from dotenv import load_dotenv
from anthropic import Anthropic

BACKEND_ROOT = Path(__file__).resolve().parent
load_dotenv(BACKEND_ROOT / ".env")

api_key = os.getenv("ANTHROPIC_API_KEY")
model = os.getenv("ANTHROPIC_MODEL", "").strip()

if not api_key:
    raise ValueError("ANTHROPIC_API_KEY is missing.")

if not model:
    raise ValueError("ANTHROPIC_MODEL is missing.")

try:
    client = Anthropic(api_key=api_key)

    response = client.messages.create(
        model=model,
        max_tokens=100,
        messages=[
            {
                "role": "user",
                "content": "Reply with: Claude API connection successful."
            }
        ]
    )

    print("Claude connection successful!")
    print("Model:", model)

    for block in response.content:
        if block.type == "text":
            print("Response:", block.text)

    print("Input tokens:", response.usage.input_tokens)
    print("Output tokens:", response.usage.output_tokens)

except Exception as error:
    print("Claude connection failed.")
    print("Error type:", type(error).__name__)
    print("Error:", str(error))
