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
    for attempt in range(4):
        try:
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config={"response_mime_type": "application/json", "temperature": 0},
            )
            return response.text
        except Exception as error:
            # 503 = model busy, 429 = rate limit. Both are usually temporary
            busy = "503" in str(error) or "429" in str(error)
            if not busy or attempt == 3:
                raise
            time.sleep(5 * 2 ** attempt)  # waits 5, 10, 20 seconds