from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Override with EVAL_DATABASE_URL / EVAL_API_KEY in the environment.
    database_url: str = "sqlite:///./eval.db"

    # When set, write endpoints and mutations require this key. Left unset, auth is off.
    api_key: str | None = None

    model_config = SettingsConfigDict(env_prefix="EVAL_", env_file=".env")


settings = Settings()
