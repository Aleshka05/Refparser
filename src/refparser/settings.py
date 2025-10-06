from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):  # type: ignore[misc]
    app_name: str = "refparser"
    log_level: str = "INFO"
    db_url: str = "sqlite+aiosqlite:///./refparser.db"

    user_agent: str = "refparser/0.1 (+https://example.com)"
    timeout: float = 15.0
    concurrency: int = 5

    model_config = SettingsConfigDict(
        env_prefix="REFPARSER_",
        env_file=".env",
        case_sensitive=False,
    )


settings = Settings()
