"""Runtime settings for the greeter agent.

Values come from environment variables (Cloud Run manifest, Secret Manager
injection) or from a local `.env` file. No secret has a default value here.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Service identity
    APP_NAME: str = "aix-agent-greeter"
    LOG_LEVEL: str = "INFO"

    # Central model gateway (aix-infra-litellm). LITELLM_API_KEY is the agent's
    # own key, from Secret Manager secret `litellm-key-<agent>-<env>` (Terraform).
    LITELLM_BASE_URL: str = "http://localhost:4000"
    LITELLM_API_KEY: str = ""
    DEFAULT_MODEL: str = "gemini-3.5-flash-sg"
    LLM_TIMEOUT_SECONDS: float = 60.0

    # GCP project for Cloud Trace (app/telemetry.py).
    PROJECT_ID: str = "devx-cimb-ct-poc"


settings = Settings()
