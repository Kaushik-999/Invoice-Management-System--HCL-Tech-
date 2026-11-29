from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    MONGODB_URI: str

    DATABASE_NAME: str = "invoice_resolver"

    AI_SERVICE_URL: str = "http://localhost:8001"

    FRONTEND_URL: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env"
    )


settings = Settings()