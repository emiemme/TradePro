from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List, Dict, Any
from datetime import datetime
import pandas as pd
from app.models.schemas import ChartDataResponse
from app.services.market_data import get_stock_data, validate_symbol
from app.services.indicators import compute_indicators
from app.core.logging import logger

router = APIRouter()


@router.get("/{symbol}", response_model=ChartDataResponse)
def get_chart_data(
    symbol: str,
    start_date: Optional[str] = Query(None, description="Data di inizio (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="Data di fine (YYYY-MM-DD)"),
    period: str = Query("2y", description="Periodo (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)"),
    timeframe: str = Query("daily", description="Timeframe (daily, weekly, monthly)"),
    include_indicators: bool = Query(True, description="Includi indicatori tecnici nei dati")
):
    """
    Restituisce dati strutturati per creare grafici interattivi.
    Include prezzi OHLCV e indicatori tecnici.
    """
    try:
        logger.info(f"Getting chart data for symbol: {symbol}")

        # Validazione simbolo
        if not validate_symbol(symbol):
            raise HTTPException(
                status_code=400,
                detail=f"Symbol '{symbol}' not found or invalid"
            )

        # Scarica dati di mercato
        df = get_stock_data(symbol, start_date, end_date, period)
        if df.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No data available for symbol '{symbol}'"
            )

        # Resample per timeframe se necessario
        if timeframe == "weekly":
            df = df.resample('W').agg({
                'Open': 'first',
                'High': 'max',
                'Low': 'min',
                'Close': 'last',
                'Volume': 'sum'
            }).dropna()
        elif timeframe == "monthly":
            df = df.resample('M').agg({
                'Open': 'first',
                'High': 'max',
                'Low': 'min',
                'Close': 'last',
                'Volume': 'sum'
            }).dropna()

        # Calcola indicatori se richiesti
        indicators_data = {}
        if include_indicators:
            df_with_indicators = compute_indicators(df)
            # Estrai colonne degli indicatori
            indicator_columns = [
                'rsi', 'macd', 'macd_signal', 'macd_histogram',
                'sma_20', 'sma_50', 'ema_12', 'ema_26',
                'bollinger_upper', 'bollinger_middle', 'bollinger_lower',
                'stoch_k', 'stoch_d', 'williams_r', 'atr'
            ]

            for col in indicator_columns:
                if col in df_with_indicators.columns:
                    indicators_data[col] = df_with_indicators[col].fillna(0).tolist()

        # Prepara dati OHLCV
        ohlcv_data = {
            'dates': [date.strftime('%Y-%m-%d') for date in df.index],
            'open': df['Open'].tolist(),
            'high': df['High'].tolist(),
            'low': df['Low'].tolist(),
            'close': df['Close'].tolist(),
            'volume': df['Volume'].tolist() if 'Volume' in df.columns else []
        }

        response = ChartDataResponse(
            symbol=symbol.upper(),
            timeframe=timeframe,
            data=ohlcv_data,
            indicators=indicators_data if include_indicators else None,
            last_updated=datetime.now()
        )

        logger.info(f"Chart data prepared for {symbol} with {len(df)} data points")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting chart data for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get chart data for '{symbol}': {str(e)}"
        )


@router.get("/{symbol}/candlestick")
def get_candlestick_data(
    symbol: str,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    period: str = Query("3mo", description="Periodo più breve per candlestick dettagliati")
):
    """
    Restituisce dati specifici per grafici a candele (candlestick).
    Ottimizzato per visualizzazioni dettagliate.
    """
    try:
        logger.info(f"Getting candlestick data for symbol: {symbol}")

        if not validate_symbol(symbol):
            raise HTTPException(status_code=400, detail=f"Invalid symbol '{symbol}'")

        df = get_stock_data(symbol, start_date, end_date, period)
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data for '{symbol}'")

        # Formato per grafici candlestick (tipicamente usato da librerie come plotly)
        candlestick_data = []
        for idx, row in df.iterrows():
            candlestick_data.append({
                'date': idx.strftime('%Y-%m-%d'),
                'open': float(row['Open']),
                'high': float(row['High']),
                'low': float(row['Low']),
                'close': float(row['Close']),
                'volume': int(row['Volume']) if 'Volume' in row and not pd.isna(row['Volume']) else 0
            })

        return {
            "symbol": symbol.upper(),
            "data": candlestick_data,
            "data_points": len(candlestick_data),
            "last_updated": datetime.now().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting candlestick data for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get candlestick data for '{symbol}': {str(e)}"
        )


@router.get("/{symbol}/indicators/{indicator_name}")
def get_indicator_chart_data(
    symbol: str,
    indicator_name: str,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    period: str = Query("2y")
):
    """
    Restituisce dati specifici per un singolo indicatore tecnico.
    Utile per grafici dedicati a indicatori specifici.
    """
    try:
        logger.info(f"Getting {indicator_name} data for symbol: {symbol}")

        if not validate_symbol(symbol):
            raise HTTPException(status_code=400, detail=f"Invalid symbol '{symbol}'")

        df = get_stock_data(symbol, start_date, end_date, period)
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data for '{symbol}'")

        df_with_indicators = compute_indicators(df)

        # Indicatori disponibili
        available_indicators = {
            'rsi': ['rsi'],
            'macd': ['macd', 'macd_signal', 'macd_histogram'],
            'moving_averages': ['sma_20', 'sma_50', 'ema_12', 'ema_26'],
            'bollinger': ['bollinger_upper', 'bollinger_middle', 'bollinger_lower'],
            'stochastic': ['stoch_k', 'stoch_d'],
            'williams': ['williams_r'],
            'volatility': ['atr']
        }

        if indicator_name not in available_indicators:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown indicator '{indicator_name}'. Available: {list(available_indicators.keys())}"
            )

        indicator_data = {}
        indicator_columns = available_indicators[indicator_name]

        for col in indicator_columns:
            if col in df_with_indicators.columns:
                # Rimuovi NaN e converti in lista
                clean_data = df_with_indicators[col].fillna(0).tolist()
                indicator_data[col] = clean_data

        return {
            "symbol": symbol.upper(),
            "indicator": indicator_name,
            "dates": [date.strftime('%Y-%m-%d') for date in df.index],
            "price_data": df['Close'].tolist(),
            "indicator_data": indicator_data,
            "data_points": len(df),
            "last_updated": datetime.now().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting {indicator_name} data for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get {indicator_name} data for '{symbol}': {str(e)}"
        )
