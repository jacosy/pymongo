from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "fastapi_db"

    class Config:
        env_file = ".env"


settings = Settings()
