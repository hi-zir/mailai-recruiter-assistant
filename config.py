from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str
    openai_model: str = "gpt-4.1-mini"
    resume_path: Path
    gmail_credentials_path: Path = Path("credentials.json")
    gmail_token_path: Path = Path("token.json")
    database_path: Path = Path("mailai.db")
    draft_only: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
