import yfinance as yf
from typing import List, Dict, Any
from datetime import datetime
from app.core.logging import logger
import re

# Simple sentiment analysis logic (similar to reddit.py)
SENTIMENT_WORDS = {
    "bullish": ["growth", "positive", "buy", "upgrade", "outperform", "gain", "profit", "beat", "strong", "bullish", "record", "rising", "expansion"],
    "bearish": ["decline", "negative", "sell", "downgrade", "underperform", "loss", "miss", "weak", "bearish", "falling", "contraction", "risk", "warning"]
}

def analyze_text_sentiment(text: str) -> float:
    """Analizza il sentiment di un testo (-1 a 1)"""
    if not text:
        return 0
    
    text_lower = text.lower()
    bullish_count = sum(1 for word in SENTIMENT_WORDS["bullish"] if word in text_lower)
    bearish_count = sum(1 for word in SENTIMENT_WORDS["bearish"] if word in text_lower)
    
    if bullish_count + bearish_count == 0:
        return 0
    
    return round((bullish_count - bearish_count) / (bullish_count + bearish_count), 3)

def get_ticker_news(symbol: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Recupera le ultime news per un simbolo via yfinance e ne analizza il sentiment.
    """
    try:
        ticker = yf.Ticker(symbol)
        news_items = ticker.news
        
        if not news_items:
            logger.warning(f"No news found for {symbol}")
            return []
            
        processed_news = []
        total_sentiment = 0
        
        for item in news_items[:limit]:
            title = item.get('title', '')
            publisher = item.get('publisher', 'Unknown')
            link = item.get('link', '')
            pub_time = item.get('providerPublishTime', 0)
            
            sentiment = analyze_text_sentiment(title)
            total_sentiment += sentiment
            
            processed_news.append({
                "title": title,
                "publisher": publisher,
                "link": link,
                "sentiment": sentiment,
                "published_at": datetime.fromtimestamp(pub_time).isoformat() if pub_time else None
            })
            
        return processed_news
        
    except Exception as e:
        logger.error(f"Error fetching news for {symbol}: {e}")
        return []

def get_news_sentiment_summary(symbol: str) -> Dict[str, Any]:
    """
    Ritorna un riepilogo del sentiment delle news.
    """
    news = get_ticker_news(symbol)
    if not news:
        return {
            "average_sentiment": 0,
            "sentiment_label": "NEUTRAL",
            "news_count": 0,
            "news_items": []
        }
    
    avg_sentiment = sum(item['sentiment'] for item in news) / len(news)
    
    label = "NEUTRAL"
    if avg_sentiment > 0.15:
        label = "BULLISH"
    elif avg_sentiment < -0.15:
        label = "BEARISH"
        
    return {
        "average_sentiment": round(avg_sentiment, 3),
        "sentiment_label": label,
        "news_count": len(news),
        "news_items": news
    }
