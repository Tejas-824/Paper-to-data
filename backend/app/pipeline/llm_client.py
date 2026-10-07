import httpx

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
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config={"response_mime_type": "application/json", "temperature": 0},
    )
    return response.text