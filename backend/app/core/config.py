import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # API Configuration
    api_v1_prefix: str = "/api/v1"
    debug: bool = False
    project_name: str = "Financial Analysis API"
    version: str = "1.0.0"

    # CORS
    backend_cors_origins: List[str] = ["http://localhost:3000", "http://localhost:5173", "http://localhost:8080"]

    # Database PostgreSQL
    database_host: str = "localhost"
    database_port: int = 5432
    database_name: str = "trading_app"
    database_user: str = "postgres"
    database_password: str = "postgres"
    
    @property
    def database_url(self) -> str:
        return f"postgresql://{self.database_user}:{self.database_password}@{self.database_host}:{self.database_port}/{self.database_name}"

    # JWT
    secret_key: str = "your-super-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours

    # Market Data
    default_start_date: str = "2020-01-01"
    max_data_points: int = 10000

    # Forecasting
    forecast_days: int = 30
    train_test_split: float = 0.8

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
