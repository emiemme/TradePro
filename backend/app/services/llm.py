import httpx
import json
from typing import Dict, Any, Optional, List, AsyncGenerator
from app.core.config import settings
from app.core.logging import logger

async def chat_with_ai_stream(symbol: str, user_message: str, current_data: Dict[str, Any], history: List[Dict[str, str]] = []) -> AsyncGenerator[str, None]:
    """
    Gestisce una conversazione interattiva in streaming con l'LLM.
    """
    
    context = f"""
    CONTESTO ATTUALE PER {symbol}:
    - Prezzo: ${current_data.get('last_price', 'N/A')}
    - RSI: {current_data.get('indicators', {}).get('rsi', 'N/A')}
    - Smart Money: {current_data.get('volume_analysis', {}).get('description', 'N/A')}
    - News Sentiment: {current_data.get('news_sentiment', {}).get('sentiment_label', 'N/A')}
    """

    system_prompt = f"""
    Sei TradePro AI, un assistente finanziario esperto. 
    Analizza i dati tecnici e fondamentali forniti. Sii sintetico, tecnico ma chiaro.
    Se l'utente fa domande non finanziarie, rifiuta garbatamente.
    {context}
    """

    full_prompt = f"System: {system_prompt}\n"
    for msg in history:
        full_prompt += f"{msg['role'].capitalize()}: {msg['content']}\n"
    full_prompt += f"User: {user_message}\nAssistant:"

    url = settings.ollama_url.rstrip('/')
    
    payload = {
        "model": settings.ollama_model,
        "prompt": full_prompt,
        "stream": True,
        "options": {"temperature": 0.2}
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream("POST", url, json=payload) as response:
                if response.status_code != 200:
                    yield f"Errore AI (Status {response.status_code}). Verifica che Ollama sia attivo e il modello '{settings.ollama_model}' scaricato."
                    return

                async for line in response.aiter_lines():
                    if line:
                        chunk = json.loads(line)
                        if "response" in chunk:
                            yield chunk["response"]
                        if chunk.get("done"):
                            break
    except Exception as e:
        logger.error(f"Errore streaming Ollama: {str(e)}")
        yield f"Errore di connessione con l'agente AI locale. Verifica l'URL {url}"
