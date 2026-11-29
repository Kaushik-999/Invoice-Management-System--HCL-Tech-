from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    MONGODB_URI: str

    DATABASE_NAME: str = "invoice_resolver"

    AI_SERVICE_URL: str = "http://localhost:8001"

    FRONTEND_URL: str = "http://localhost:3000"

    GEMINI_API_KEY: str | None = None

    GEMINI_MODEL: str = "gemini-2.5-flash"

    model_config = SettingsConfigDict(
        env_file=".env"
    )


settings = Settings()