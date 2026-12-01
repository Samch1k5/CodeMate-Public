from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Secrets required to run the bot, loaded from environment or a local .env file."""
    bot_token: SecretStr = Field(validation_alias="BOT_TOKEN")
    anthropic_api_key: SecretStr = Field(validation_alias="ANTHROPIC_API_KEY")
    payment_token: SecretStr = Field(validation_alias="PAYMENT_TOKEN")
    admin_id: int | None = Field(default=None, validation_alias="ADMIN_ID")
    offer_path: str | None = Field(default=None, validation_alias="OFFER_PATH")
    claude_model: str = Field(default="claude-sonnet-4-6", validation_alias="CLAUDE_MODEL")
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


config = Settings()
