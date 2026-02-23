import pandas_ta as ta
import pandas as pd
from typing import List
from app.services.market_data import get_stock_data, get_sp500_symbols, get_euronext100_symbols, get_ftsemib_symbols
from app.models.schemas import SwingPrecisionResult, SwingPrecisionStatus
from app.core.logging import logger

def compute_swing_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcola gli indicatori necessari per l'algoritmo Swing Precision.
    """
    if df.empty:
        return df
    
    df = df.copy()
    
    # SMA 50, 200
    df['sma_50'] = ta.sma(df['Close'], length=50)
    df['sma_200'] = ta.sma(df['Close'], length=200)
    
    # RSI 7
    df['rsi_7'] = ta.rsi(df['Close'], length=7)
    
    # MACD
    macd = ta.macd(df['Close'], fast=12, slow=26, signal=9)
    if macd is not None:
        df['macd'] = macd['MACD_12_26_9']
        df['macd_signal'] = macd['MACDs_12_26_9']
        df['macd_histogram'] = macd['MACDh_12_26_9']

    # ATR (Average True Range) for Stop Loss
    df['atr'] = ta.atr(df['High'], df['Low'], df['Close'], length=14)
        
    return df

async def swing_precision_scan() -> List[SwingPrecisionResult]:
    """
    Esegue la scansione dei titoli con l'algoritmo Swing Precision.
    """
    logger.info("Starting Swing Precision scan...")
    
    sp500 = get_sp500_symbols()
    euronext100 = get_euronext100_symbols()
    ftsemib = get_ftsemib_symbols()
    
    symbols = list(set(sp500 + euronext100 + ftsemib))
    
    results = []
    
    if not symbols:
        logger.warning("Could not retrieve any symbols for Swing Precision scan.")
        return []

    for symbol in symbols:
        try:
            df = get_stock_data(symbol, period="1y")
            if df.empty or len(df) < 200:
                logger.debug(f"Skipping {symbol}: insufficient data.")
                continue

            df_with_indicators = compute_swing_indicators(df)
            
            latest = df_with_indicators.iloc[-1]
            previous = df_with_indicators.iloc[-2]

            # Algoritmo Swing Precision
            # Step 1: Trend Primario e Secondario
            price = latest['Close']
            sma50 = latest['sma_50']
            sma200 = latest['sma_200']
            
            if not (price > sma200 and price > sma50):
                continue
                
            # Step 2: Condizioni RSI e MACD
            rsi_7 = latest['rsi_7']
            if not (45 <= rsi_7 <= 60):
                continue
            
            # Dinamica RSI: Il valore attuale deve essere inferiore al valore di 3-5 giorni fa
            rsi_3_days_ago = df_with_indicators.iloc[-4]['rsi_7']
            if rsi_7 >= rsi_3_days_ago:
                continue

            # Filtro MACD
            macd = latest['macd']
            macd_signal = latest['macd_signal']
            macd_hist = latest['macd_histogram']
            macd_hist_prev = previous['macd_histogram']
            
            if not (macd > macd_signal and macd_hist < macd_hist_prev):
                continue
                
            # Se tutte le condizioni sono soddisfatte, calcola lo stop loss e aggiungi
            stop_loss = previous['Low'] - previous['atr']
            
            result = SwingPrecisionResult(
                ticker=symbol,
                status=SwingPrecisionStatus.BUY,
                price=price,
                sma50=sma50,
                sma200=sma200,
                rsi=rsi_7,
                macd=macd,
                signal=macd_signal,
                stop_loss=stop_loss
            )
            results.append(result)
            logger.info(f"Found Swing Precision 'BUY' signal for {symbol}")

        except Exception as e:
            logger.warning(f"Could not analyze symbol {symbol} during Swing Precision scan: {str(e)}")
            continue
            
    logger.info(f"Swing Precision scan completed. Found {len(results)} results.")
    return results
