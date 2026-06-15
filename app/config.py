from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://pay_user:pay_password@db:5432/pay_db"
    SECRET_KEY: str = "supersecretkey1234567890abcdef12"
    WEBHOOK_SECRET: str = "gfdmhghif38yrf9ew0jkf32"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
