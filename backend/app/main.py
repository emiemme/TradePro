from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.services.database import db_service
from app.core.logging import logger
from app.core.config import settings

app = FastAPI(
    title=settings.project_name,
    description="API per analisi finanziarie avanzate con indicatori tecnici, valuation e forecasting",
    version="1.0.0"
)

# CORS middleware per connessione frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(api_router, prefix="/api/v1")


@app.on_event("startup")
async def startup_event():
    """Inizializza il database all'avvio"""
    try:
        logger.info("Inizializzazione database...")
        await db_service.init_db()
        logger.info("Database inizializzato con successo")
    except Exception as e:
        logger.error(f"Errore inizializzazione database: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Chiude le connessioni allo shutdown"""
    await db_service.disconnect()


@app.get("/")
def root():
    return {"message": "Financial Analysis API", "status": "running"}
