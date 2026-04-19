from fastapi import APIRouter, HTTPException, Body
from fastapi.responses import StreamingResponse
from typing import List, Dict, Any, Optional
from app.services.llm import chat_with_ai_stream
from app.services.market_data import get_latest_price, get_stock_data
from app.services.indicators import compute_indicators, get_indicator_summary
from app.core.logging import logger

router = APIRouter()

@router.post("/")
async def chat_endpoint(
    message: str = Body(..., embed=True),
    symbol: Optional[str] = Body(None, embed=True),
    history: List[Dict[str, str]] = Body([], embed=True)
):
    """
    Endpoint per chattare con l'assistente finanziario in streaming.
    """
    try:
        current_data = {}
        if symbol:
            df = get_stock_data(symbol, period="5d")
            if not df.empty:
                df_ind = compute_indicators(df)
                indicators = get_indicator_summary(df_ind)
                price, _, _ = get_latest_price(symbol)
                
                current_data = {
                    "last_price": price,
                    "indicators": indicators,
                    "volume_analysis": {"description": "Analisi volumi disponibile nel tab Smart Money"}
                }

        return StreamingResponse(
            chat_with_ai_stream(symbol or "Generale", message, current_data, history),
            media_type="text/event-stream"
        )

    except Exception as e:
        logger.error(f"Errore nell'endpoint chat: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
