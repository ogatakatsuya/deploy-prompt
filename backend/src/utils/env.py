import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Env(BaseSettings):
  GEMINI_API_KEY: str
  PROMPT_DIR: str = "/home/ogata-katsuya/Dev/deploy-prompt/prompts"

  # AppConfig settings
  APPCONFIG_HOST: str = "localhost:2772"
  APPCONFIG_APPLICATION: str = "myapp"
  APPCONFIG_ENVIRONMENT: str = "dev"
  APPCONFIG_PROFILE: str = "prompts"
  APPCONFIG_CACHE_TTL: float = 5.0

  model_config = SettingsConfigDict(
    env_file=f"{os.path.dirname(os.path.abspath(__file__))}/../../.env",
    env_file_encoding="utf-8",
    extra="ignore",
  )


env = Env()  # type: ignore
