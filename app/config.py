from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/org_directory"
    API_KEY: str = "secret-api-key"

    class Config:
        env_file = ".env"


settings = Settings()
