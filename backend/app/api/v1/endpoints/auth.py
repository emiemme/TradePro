from fastapi import APIRouter, HTTPException, Depends, status
from typing import Optional

from app.services.database import db_service
from app.models.schemas import UserCreate, UserLogin, TokenResponse, UserResponse
from app.core.logging import logger

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """
    Registra un nuovo utente.
    
    - **name**: Nome completo
    - **email**: Email valida (univoca)
    - **password**: Password (min 6 caratteri)
    """
    try:
        logger.info(f"Registrazione nuovo utente: {user_data.email}")
        
        # Verifica se l'utente esiste già
        existing_user = await db_service.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email già registrata"
            )
        
        # Crea nuovo utente
        user = await db_service.create_user(user_data)
        
        # Genera token
        access_token = db_service.create_access_token(user.id, user.email)
        
        logger.info(f"Utente registrato con successo: {user.id}")
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Errore registrazione: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Errore durante la registrazione: {str(e)}"
        )


@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLogin):
    """
    Login utente.
    
    - **email**: Email dell'account
    - **password**: Password dell'account
    """
    try:
        logger.info(f"Login tentativo: {login_data.email}")
        
        # Autentica utente
        user_data = await db_service.authenticate_user(login_data)
        
        if not user_data:
            logger.warning(f"Login fallito: {login_data.email}")
            raise HTTPException(
                status_code=401,
                detail="Email o password non validi"
            )
        
        # Genera token
        access_token = db_service.create_access_token(
            user_data["id"], 
            user_data["email"]
        )
        
        user = UserResponse(
            id=user_data["id"],
            name=user_data["name"],
            email=user_data["email"],
            role=user_data["role"],
            is_active=user_data["is_active"],
            created_at=user_data["created_at"]
        )
        
        logger.info(f"Login riuscito: {user_data['id']}")
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Errore login: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Errore durante il login: {str(e)}"
        )


@router.get("/me", response_model=UserResponse)
async def get_me(token: str = None):
    """
    Ottieni informazioni sull'utente corrente.
    Usa il token JWT per identificare l'utente.
    """
    try:
        if not token:
            raise HTTPException(
                status_code=401,
                detail="Token non fornito"
            )
        
        # Rimuovi 'Bearer ' dal token
        if token.startswith("Bearer "):
            token = token[7:]
        
        # Decodifica token
        payload = db_service.decode_token(token)
        
        if not payload:
            raise HTTPException(
                status_code=401,
                detail="Token non valido o scaduto"
            )
        
        user_id = payload.get("sub")
        email = payload.get("email")
        
        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Token non valido"
            )
        
        # Ottieni utente
        user = await db_service.get_user_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=404,
                detail="Utente non trovato"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=403,
                detail="Account disattivato"
            )
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Errore get_me: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Errore: {str(e)}"
        )


@router.post("/logout")
async def logout():
    """
    Logout (il token viene invalidato lato client).
    """
    return {"message": "Logout effettuato con successo"}


@router.get("/me", response_model=UserResponse)
async def get_me(token: str = None):
    """
    Ottieni informazioni sull'utente corrente.
    Usa il token JWT per identificare l'utente.
    """
    try:
        if not token:
            raise HTTPException(
                status_code=401,
                detail="Token non fornito"
            )
        
        # Rimuovi 'Bearer ' dal token
        if token.startswith("Bearer "):
            token = token[7:]
        
        # Decodifica token
        payload = db_service.decode_token(token)
        
        if not payload:
            raise HTTPException(
                status_code=401,
                detail="Token non valido o scaduto"
            )
        
        user_id = payload.get("sub")
        email = payload.get("email")
        
        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Token non valido"
            )
        
        # Ottieni utente
        user = await db_service.get_user_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=404,
                detail="Utente non trovato"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=403,
                detail="Account disattivato"
            )
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Errore get_me: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Errore: {str(e)}"
        )


@router.post("/logout")
async def logout():
    """
    Logout (il token viene invalidato lato client).
    """
    return {"message": "Logout effettuato con successo"}
