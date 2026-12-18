from google.genai import types
from check import client, with_retry


def extract_text(image_bytes, mime_type):
    resp = with_retry(
        lambda: client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                "Extract all the text from this screenshot exactly as written. "
                "Return only the text, nothing else. "
                "If there is no readable text, return an empty string.",
            ],
        )
    )
    return (resp.text or "").strip()