import logging
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)


def safe_error_response(status_code: int, user_message: str, internal_exception: Exception = None) -> HTTPException:
    """
    Logga l'eccezione interna in modo sicuro nei log di sistema
    e restituisce una HTTPException con un messaggio utente sanificato.
    """
    if internal_exception:
        logger.error(f"Internal Error [{status_code}]: {user_message} | Trace: {str(internal_exception)}", exc_info=True)
    else:
        logger.warning(f"Client Error [{status_code}]: {user_message}")
        
    return HTTPException(
        status_code=status_code,
        detail=user_message
    )
