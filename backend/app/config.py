from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database. Point this at Postgres in production, e.g.
    # postgresql+psycopg2://user:pass@host:5432/report2response
    database_url: str = "sqlite:///./report2response.db"

    # Auth
    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 12

    # LLM
    llm_api_key: str = ""
    llm_model: str = "claude-sonnet-4-6"
    ai_confidence_threshold: float = 0.75

    # CORS: the frontend origin allowed to call this API
    frontend_url: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
