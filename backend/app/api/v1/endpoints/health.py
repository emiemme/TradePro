from fastapi import APIRouter, HTTPException
from datetime import datetime
import psutil
import platform
from app.core.logging import logger

router = APIRouter()


@router.get("/")
def health_check():
    """
    Health check endpoint che verifica lo stato del servizio.
    """
    try:
        # Informazioni di sistema di base
        system_info = {
            "timestamp": datetime.now().isoformat(),
            "status": "healthy",
            "service": "Financial Analysis API",
            "version": "1.0.0",
            "system": {
                "platform": platform.system(),
                "platform_version": platform.version(),
                "python_version": platform.python_version(),
            }
        }

        # Informazioni sulle risorse di sistema
        try:
            system_info["resources"] = {
                "cpu_percent": psutil.cpu_percent(interval=1),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_percent": psutil.disk_usage('/').percent,
            }
        except ImportError:
            logger.warning("psutil not available for resource monitoring")
            system_info["resources"] = "psutil not available"
        except Exception as e:
            logger.warning(f"Error getting system resources: {str(e)}")
            system_info["resources"] = "error"

        return system_info

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Health check failed: {str(e)}"
        )


@router.get("/ping")
def ping():
    """
    Semplice ping endpoint per verificare che l'API sia raggiungibile.
    """
    return {
        "message": "pong",
        "timestamp": datetime.now().isoformat(),
        "status": "ok"
    }
