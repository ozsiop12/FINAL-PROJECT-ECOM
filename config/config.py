from pydantic import BaseSettings
from typing import Optional


class Config(BaseSettings):
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "rootpassword"
    MYSQL_DATABASE: str = "user_db"
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3307

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_TTL: int = 100

    SELLER_SERVICE_BASE_URL: str = "http://localhost:8081"

    SECRET_KEY: str = "message_app"
    ALGORITHM: str = "HS256"
    TOKEN_EXPIRY_TIME: float = 20.0

    OPENAI_API_KEY: str = ""
    MAX_PROMPTS_PER_SESSION: int = 5

    class Config:
        env_file = ".env"
        extra = "ignore"  # Ignore extra environment variables

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"mysql+aiomysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
        )


config = Config()