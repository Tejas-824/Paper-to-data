import httpx
import time

from app.config import settings


def ask_ollama(prompt: str) -> str:
    response = httpx.post(
        f"{settings.ollama_url}/api/generate",
        json={
            "model": settings.ollama_model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
        },
        timeout=300,  # small local models can be slow on CPU
    )
    response.raise_for_status()
    return response.json()["response"]


def ask_gemini(prompt: str) -> str:
    from google import genai  # imported here so the app runs without a key

    client = genai.Client(api_key=settings.gemini_api_key)
    last_error = None

    # if the main model is busy, try the lighter one with the same key
    for model in (settings.gemini_model, settings.gemini_fallback_model):
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config={"response_mime_type": "application/json", "temperature": 0},
                )
                return response.text
            except Exception as error:
                last_error = error
                busy = "503" in str(error) or "429" in str(error)
                if not busy:
                    raise
                time.sleep(3 * 2 ** attempt)  # waits 3, 6, 12 seconds
    raise last_error