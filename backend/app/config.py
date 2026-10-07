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

    # models
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"  # model names change, check the current one

    # below this score, a human has to review the document
    confidence_threshold: float = 0.85

    tesseract_cmd: str = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()