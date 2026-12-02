from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/papertodata"
    storage_dir: str = "storage"

    # upload limits
    max_file_mb: int = 10
    max_pages: int = 10

    # worker
    max_attempts: int = 3
    poll_seconds: int = 2

    # models (Ollama is optional now, only used if you add it back to providers)
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"

    # Gemini is the main model. Model names change, so check the list if you get a 404
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.1-flash-lite"
    gemini_fallback_model: str = "gemini-3.1-flash-lite"
    # max Gemini calls per day, keeps us inside the free tier
    gemini_daily_limit: int = 200

    # share of auto-approved documents a human still double-checks
    sample_rate: float = 0.1

    # below this score, a human has to review the document
    confidence_threshold: float = 0.85

    tesseract_cmd: str = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    model_config = SettingsConfigDict(env_file=".env")

        # on Render there is no free worker, so the API runs it as a thread
    run_worker_in_api: bool = False
    # the Vercel site address, so the browser is allowed to call the API
    frontend_url: str = ""


settings = Settings()