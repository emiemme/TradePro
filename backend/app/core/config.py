import os
import json
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings

print(f"DEBUG: Value of BACKEND_CORS_ORIGINS env var is: '{os.getenv('BACKEND_CORS_ORIGINS')}'")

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

    # Database - I default qui verranno sovrascritti dal .env di Docker
    database_host: str = "db"  # Cambiato da localhost a db
    database_port: int = 5432
    database_name: str = "trading_app"
    database_user: str = "postgres"
    database_password: str = "postgres"
    
    @property
    def database_url(self) -> str:
        return f"postgresql://{self.database_user}:{self.database_password}@{self.database_host}:{self.database_port}/{self.database_name}"

    # ... resto dei settings ...

    model_config = {
        "case_sensitive": False, # Metti False per evitare problemi tra DATABASE_HOST e database_host
        "extra": "ignore"
    }

settings = Settings()