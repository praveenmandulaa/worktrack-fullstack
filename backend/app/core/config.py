
import os

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)

from sqlalchemy import URL


class Settings(BaseSettings):

    APP_NAME: str = "WorkTrack API"

    APP_VERSION: str = "1.0.0"

    APP_ENV: str = "development"

    DB_HOST: str = "localhost"

    DB_PORT: int = 5432

    DB_NAME: str

    DB_USER: str

    DB_PASSWORD: str

    JWT_SECRET_KEY: str

    JWT_ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def database_url(self) -> URL:

        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASSWORD,
            host=self.DB_HOST,
            port=self.DB_PORT,
            database=self.DB_NAME
        )


def get_settings() -> Settings:

    env_file = os.getenv(
        "ENV_FILE",
        ".env"
    )

    config = Settings(_env_file=env_file)

    # Safety check for automated testing
    if env_file == ".env.test" or config.APP_ENV == "testing":

        if (
            config.APP_ENV != "testing"
            or config.DB_NAME != "worktrack_test_db"
        ):

            raise RuntimeError(
                "Testing must use worktrack_test_db"
            )

    return config


settings = get_settings()
