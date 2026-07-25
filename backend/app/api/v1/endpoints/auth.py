from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional

from app.services.database import db_service
from app.models.schemas import UserCreate, UserLogin, TokenResponse, UserResponse
from app.core.logging import logger
from app.core.exceptions import safe_error_response

router = APIRouter()
security_bearer = HTTPBearer(auto_error=False)


async def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer)) -> UserResponse:
    """
    Dependency per estrarre e verificare l'utente dal token JWT Bearer.
    """
    if not credentials or not credentials.credentials:
        raise safe_error_response(status.HTTP_401_UNAUTHORIZED, "Token di autenticazione non fornito")

    token = credentials.credentials
    payload = db_service.decode_token(token)

    if not payload or "sub" not in payload:
        raise safe_error_response(status.HTTP_401_UNAUTHORIZED, "Token non valido o scaduto")

    user_id = int(payload.get("sub"))
    user = await db_service.get_user_by_id(user_id)


    if not user:
        raise safe_error_response(status.HTTP_404_NOT_FOUND, "Utente non trovato")

    if not user.is_active:
        raise safe_error_response(status.HTTP_403_FORBIDDEN, "Account utente disattivato")

    return UserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """
    Registra un nuovo utente.
    """
    try:
        logger.info(f"Registrazione nuovo utente: {user_data.email}")
        
        existing_user = await db_service.get_user_by_email(user_data.email)
        if existing_user:
            raise safe_error_response(status.HTTP_400_BAD_REQUEST, "Email già registrata")
        
        user = await db_service.create_user(user_data)
        access_token = db_service.create_access_token(user.id, user.email)
        
        logger.info(f"Utente registrato con successo: {user.id}")
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise safe_error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, "Errore durante la registrazione", e)


@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLogin):
    """
    Login utente.
    """
    try:
        logger.info(f"Tentativo login: {login_data.email}")
        
        user_data = await db_service.authenticate_user(login_data)
        if not user_data:
            raise safe_error_response(status.HTTP_401_UNAUTHORIZED, "Email o password non validi")
        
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
        
        logger.info(f"Login riuscito per utente ID: {user_data['id']}")
        
        return TokenResponse(
            access_token=access_token,
            user=user
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise safe_error_response(status.HTTP_500_INTERNAL_SERVER_ERROR, "Errore durante il login", e)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: UserResponse = Depends(get_current_user)):
    """
    Ottieni informazioni sull'utente corrente.
    """
    return current_user


@router.post("/logout")
async def logout():
    """
    Logout (invalidazione lato client).
    """
    return {"message": "Logout effettuato con successo"}
