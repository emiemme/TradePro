import json
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Configuration
    api_v1_prefix: str = "/api/v1"
    debug: bool = False
    project_name: str = "Financial Analysis API"
    
    # CORS - Gestione migliorata per Docker
    backend_cors_origins: List[str] = ["http://localhost:5173", "http://localhost:7500"]

    @field_validator("backend_cors_origins", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str):
            if v.startswith("["):
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    # Fallback for invalid JSON that looks like a list
                    v = v.strip('[]')
            
            # Split by comma and filter empty strings
            return [origin.strip() for origin in v.split(',') if origin.strip()]
        
        if isinstance(v, list):
            return v
        
        raise ValueError(f"Invalid type for backend_cors_origins: {type(v)}")
    # Security / JWT — SECRET_KEY deve essere impostato come variabile d'ambiente
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Database - I default qui verranno sovrascritti dal .env di Docker
    database_host: str = "db"  # Cambiato da localhost a db
    database_port: int = 5432
    database_name: str = "trading_app"
    database_user: str = "postgres"
    database_password: str = "postgres"
    
    @property
    def database_url(self) -> str:
        return f"postgresql://{self.database_user}:{self.database_password}@{self.database_host}:{self.database_port}/{self.database_name}"

    # Market Data
    default_start_date: str = "2020-01-01"
    max_data_points: int = 10000

    # Forecasting
    forecast_days: int = 30
    train_test_split: float = 0.8

    # Logging
    log_level: str = "INFO"

    model_config = {
        "case_sensitive": False, # Metti False per evitare problemi tra DATABASE_HOST e database_host
        "extra": "ignore"
    }

settings = Settings()