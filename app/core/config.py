from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    API_KEY: str = Field(default="secret-key")
    DATABASE_URL: str = Field(default="sqlite:///./app.db")
    APP_NAME: str = Field(default="API каталогов")
    SEED_ON_STARTUP: bool = Field(default=False)

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


settings = Settings()
