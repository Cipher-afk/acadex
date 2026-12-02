from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    BOT_TOKEN: str
    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_PASSWORD: str
    PAYMENT_SECRET_KEY: str
    # PAYSTACK_LINK: str
    DOMAIN_NAME: str
    ADMINS_CODE: str
    ADMINS_TELEGRAM_ID: int
    FERNET_KEY: str
    # Optional: shared secret for the internal /init-payment endpoint (disabled when empty)
    INTERNAL_API_TOKEN: str = ""
    # Optional: Paystack customer email. When empty a per-user placeholder is used.
    PAYSTACK_EMAIL: str = ""
    model_config = SettingsConfigDict(env_file="./.env", extra="ignore")


settings = Settings()
