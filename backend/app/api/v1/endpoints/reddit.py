from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime
from app.services.reddit import RedditSentimentAnalyzer
from app.core.logging import logger

router = APIRouter()


@router.get("/daily-thread")
async def get_wsb_daily_thread():
    """Recupera il thread giornaliero 'What Are Your Moves Tomorrow' da wallstreetbets."""
    try:
        logger.info("Fetching WSB daily thread")
        async with RedditSentimentAnalyzer() as analyzer:
            result = await analyzer.get_wsb_daily_thread()
        
        if not result:
            raise HTTPException(status_code=500, detail="Failed to fetch WSB daily thread")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching WSB daily thread: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch WSB data: {str(e)}")


@router.get("/trending")
async def get_trending_tickers(limit: int = Query(20, description="Numero di ticker da restituire")):
    """Restituisce i ticker più discussi su wallstreetbets."""
    try:
        logger.info(f"Fetching trending tickers (limit: {limit})")
        async with RedditSentimentAnalyzer() as analyzer:
            results = await analyzer.get_trending_tickers(limit)
        
        return {
            "tickers": results,
            "count": len(results),
            "retrieved_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching trending tickers: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch trending tickers: {str(e)}")


@router.get("/sentiment/{symbol}")
async def get_ticker_sentiment(symbol: str, days: int = Query(7, description="Giorni di analisi")):
    """Analizza il sentiment per un ticker specifico su wallstreetbets."""
    try:
        logger.info(f"Fetching sentiment for {symbol} (last {days} days)")
        
        if not symbol.isalpha() or len(symbol) < 1 or len(symbol) > 5:
            raise HTTPException(status_code=400, detail="Invalid symbol format")
        
        async with RedditSentimentAnalyzer() as analyzer:
            result = await analyzer.analyze_ticker_sentiment(symbol.upper(), days)
        
        if not result:
            raise HTTPException(status_code=404, detail=f"No sentiment data found for {symbol}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching sentiment for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch sentiment: {str(e)}")


@router.get("/market-sentiment")
async def get_market_sentiment():
    """Restituisce una panoramica del sentiment di mercato basato su WSB."""
    try:
        logger.info("Fetching market sentiment overview")
        async with RedditSentimentAnalyzer() as analyzer:
            result = await analyzer.get_wsb_daily_thread()
        
        if not result:
            raise HTTPException(status_code=500, detail="Failed to analyze market sentiment")
        
        return {
            "overall_sentiment": result.get("market_sentiment", "NEUTRAL"),
            "sentiment_score": result.get("average_sentiment", 0),
            "top_tickers": result.get("top_tickers", [])[:10],
            "comments_analyzed": result.get("comments_count", 0),
            "last_updated": result.get("scraped_at", datetime.now().isoformat())
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching market sentiment: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch market sentiment: {str(e)}")


@router.post("/analyze-text")
async def analyze_text_sentiment(text: str = Query(..., description="Testo da analizzare")):
    """Analizza il sentiment di un testo arbitrario."""
    try:
        if not text or len(text) < 10:
            raise HTTPException(status_code=400, detail="Text too short for analysis")
        
        async with RedditSentimentAnalyzer() as analyzer:
            tickers = analyzer.extract_tickers(text)
            sentiment = analyzer.analyze_sentiment(text)
        
        return {
            "text_preview": text[:200] + "..." if len(text) > 200 else text,
            "sentiment_score": sentiment,
            "sentiment_label": "BULLISH" if sentiment > 0.2 else "BEARISH" if sentiment < -0.2 else "NEUTRAL",
            "extracted_tickers": tickers,
            "analyzed_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing text: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze text: {str(e)}")
