import pandas_ta as ta
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from app.core.logging import logger


def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcola tutti gli indicatori tecnici per il DataFrame fornito.

    Args:
        df: DataFrame con colonne OHLCV

    Returns:
        DataFrame con colonne degli indicatori aggiunte
    """
    if df.empty:
        logger.warning("Empty DataFrame provided to compute_indicators")
        return df

    try:
        df = df.copy()

        # RSI (Relative Strength Index)
        df['rsi'] = ta.rsi(df['Close'], length=14)

        # MACD (Moving Average Convergence Divergence)
        macd = ta.macd(df['Close'], fast=12, slow=26, signal=9)
        if macd is not None:
            df['macd'] = macd['MACD_12_26_9']
            df['macd_signal'] = macd['MACDs_12_26_9']
            df['macd_histogram'] = macd['MACDh_12_26_9']

        # Medie mobili semplici
        df['sma_20'] = ta.sma(df['Close'], length=20)
        df['sma_50'] = ta.sma(df['Close'], length=50)
        df['sma_200'] = ta.sma(df['Close'], length=200)

        # Medie mobili esponenziali
        df['ema_12'] = ta.ema(df['Close'], length=12)
        df['ema_26'] = ta.ema(df['Close'], length=26)

        # Bollinger Bands
        bb_length = min(20, len(df) - 1) if len(df) > 5 else 5
        bb = ta.bbands(df['Close'], length=bb_length, std=2)
        if bb is not None:
            bb_cols = bb.columns.tolist()
            upper_col = next((col for col in bb_cols if 'BBU' in col or 'upper' in col.lower()), None)
            middle_col = next((col for col in bb_cols if 'BBM' in col or 'middle' in col.lower()), None)
            lower_col = next((col for col in bb_cols if 'BBL' in col or 'lower' in col.lower()), None)

            if upper_col: df['bollinger_upper'] = bb[upper_col]
            if middle_col: df['bollinger_middle'] = bb[middle_col]
            if lower_col: df['bollinger_lower'] = bb[lower_col]

        # Stochastic Oscillator
        stoch_length = min(14, len(df) - 1) if len(df) > 5 else 5
        stoch = ta.stoch(df['High'], df['Low'], df['Close'], k=stoch_length, d=3, smooth_k=3)
        if stoch is not None:
            stoch_cols = stoch.columns.tolist()
            k_col = next((col for col in stoch_cols if 'STOCHk' in col or 'k' in col.lower()), None)
            d_col = next((col for col in stoch_cols if 'STOCHd' in col or 'd' in col.lower()), None)

            if k_col: df['stoch_k'] = stoch[k_col]
            if d_col: df['stoch_d'] = stoch[d_col]

        # Williams %R
        williams_length = min(14, len(df) - 1) if len(df) > 5 else 5
        williams_result = ta.willr(df['High'], df['Low'], df['Close'], length=williams_length)
        if williams_result is not None:
            df['williams_r'] = williams_result

        # --- Volume Flow Indicators ---
        df['mfi'] = ta.mfi(df['High'], df['Low'], df['Close'], df['Volume'], length=14)
        df['obv'] = ta.obv(df['Close'], df['Volume'])
        df['adx_vol'] = ta.ad(df['High'], df['Low'], df['Close'], df['Volume'])

        # Volume Moving Average and Anomalies
        df['vol_sma_20'] = ta.sma(df['Volume'], length=20)
        df['volume_anomaly'] = df['Volume'] > (df['vol_sma_20'] * 2)

        # ATR (Volatility)
        atr_length = min(14, len(df) - 1) if len(df) > 5 else 5
        atr_result = ta.atr(df['High'], df['Low'], df['Close'], length=atr_length)
        if atr_result is not None:
            df['atr'] = atr_result

        logger.info(f"Successfully computed indicators for DataFrame with {len(df)} rows")
        return df

    except Exception as e:
        logger.error(f"Error computing indicators: {str(e)}")
        return df


def get_indicator_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Estrae un riepilogo degli ultimi valori degli indicatori.
    """
    if df.empty:
        return {}

    try:
        latest = df.iloc[-1]
        signals = get_technical_signals(df)
        vol_analysis = get_volume_analysis(df)

        summary = {
            'rsi': latest.get('rsi'),
            'rsi_signal': signals.get('rsi', 'neutral').lower(),
            'macd': latest.get('macd'),
            'macd_signal': signals.get('macd', 'neutral').lower(),
            'macd_histogram': latest.get('macd_histogram'),
            'sma_20': latest.get('sma_20'),
            'sma_50': latest.get('sma_50'),
            'sma_200': latest.get('sma_200'),
            'ema_12': latest.get('ema_12'),
            'ema_26': latest.get('ema_26'),
            'bollinger_upper': latest.get('bollinger_upper'),
            'bollinger_middle': latest.get('bollinger_middle'),
            'bollinger_lower': latest.get('bollinger_lower'),
            'stoch_k': latest.get('stoch_k'),
            'stoch_d': latest.get('stoch_d'),
            'williams_r': latest.get('williams_r'),
            'atr': latest.get('atr'),
            # Volume additions
            'mfi': latest.get('mfi'),
            'obv': latest.get('obv'),
            'volume_anomaly': bool(latest.get('volume_anomaly', False)) if not pd.isna(latest.get('volume_anomaly')) else False,
            'volume_signal': vol_analysis.get('signal', 'neutral').lower()
        }

        for key, value in summary.items():
            if isinstance(value, (float, np.floating)) and np.isnan(value):
                summary[key] = None

        return summary

    except Exception as e:
        logger.error(f"Error getting indicator summary: {str(e)}")
        return {}


def get_technical_signals(df: pd.DataFrame) -> Dict[str, str]:
    """
    Genera segnali tecnici basati sugli indicatori.

    Args:
        df: DataFrame con indicatori calcolati

    Returns:
        Dict con segnali tecnici (BUY, SELL, HOLD)
    """
    if df.empty or len(df) < 2:
        return {}

    try:
        latest = df.iloc[-1]

        signals = {}

        # RSI signals
        rsi = latest.get('rsi')
        if rsi:
            if rsi > 70:
                signals['rsi'] = 'OVERBOUGHT'
            elif rsi < 30:
                signals['rsi'] = 'OVERSOLD'
            else:
                signals['rsi'] = 'NEUTRAL'

        # MACD signals
        macd = latest.get('macd')
        macd_signal = latest.get('macd_signal')
        if macd is not None and macd_signal is not None:
            if macd > macd_signal:
                signals['macd'] = 'BULLISH'
            elif macd < macd_signal:
                signals['macd'] = 'BEARISH'
            else:
                signals['macd'] = 'NEUTRAL'

        # Moving averages crossover
        sma_20 = latest.get('sma_20')
        sma_50 = latest.get('sma_50')
        if sma_20 and sma_50:
            if sma_20 > sma_50:
                signals['ma_crossover'] = 'BULLISH'
            elif sma_20 < sma_50:
                signals['ma_crossover'] = 'BEARISH'
            else:
                signals['ma_crossover'] = 'NEUTRAL'

        # Bollinger Bands signals
        close = latest.get('Close')
        bb_upper = latest.get('bollinger_upper')
        bb_lower = latest.get('bollinger_lower')
        if close and bb_upper and bb_lower:
            if close >= bb_upper:
                signals['bollinger'] = 'OVERBOUGHT'
            elif close <= bb_lower:
                signals['bollinger'] = 'OVERSOLD'
            else:
                signals['bollinger'] = 'NEUTRAL'

        return signals

    except Exception as e:
        logger.error(f"Error generating technical signals: {str(e)}")
        return {}


def get_volume_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Analizza i flussi di volume per identificare accumulazione o distribuzione.
    Include serie storiche brevi per il frontend.
    """
    if df.empty or len(df) < 20:
        return {"signal": "NEUTRAL", "description": "Insufficient data", "mfi": None, "obv": None, "mfi_history": [], "obv_history": []}

    try:
        # Calcoliamo i dati storici degli ultimi 20 giorni
        recent = df.tail(20)
        mfi_series = recent['mfi'].tolist()
        obv_series = recent['obv'].tolist()
        
        latest = df.iloc[-1]
        prev = df.iloc[-5] # Look back 5 days for trend

        mfi = latest.get('mfi', 50)
        obv = latest.get('obv', 0)
        obv_trend = "UP" if obv > prev.get('obv', 0) else "DOWN"
        
        signal = "NEUTRAL"
        desc = "I flussi di volume sono bilanciati."

        if mfi > 80:
            signal = "BEARISH"
            desc = "Condizione di Ipercomprato (MFI > 80). I flussi indicano una possibile distribuzione/inversione ribassista."
        elif mfi < 20:
            signal = "BULLISH"
            desc = "Condizione di Ipervenduto (MFI < 20). I flussi indicano una possibile accumulazione/rimbalzo rialzista."
        elif obv_trend == "UP" and latest['Close'] > prev['Close']:
            signal = "BULLISH"
            desc = "Il trend rialzista è sano: sia il prezzo che l'OBV stanno salendo (conferma Smart Money)."
        elif obv_trend == "DOWN" and latest['Close'] < prev['Close']:
            signal = "BEARISH"
            desc = "Il trend ribassista è confermato: sia il prezzo che l'OBV stanno scendendo."
        elif obv_trend == "DOWN" and latest['Close'] > prev['Close']:
            signal = "BEARISH"
            desc = "Divergenza Ribassista: il prezzo sale ma l'OBV scende. I 'big money' stanno vendendo mentre il prezzo sale."
        elif obv_trend == "UP" and latest['Close'] < prev['Close']:
            signal = "BULLISH"
            desc = "Divergenza Rialzista: il prezzo scende ma l'OBV sale. Segnale di accumulazione silenziosa degli investitori istituzionali."
            
        return {
            "signal": signal, 
            "description": desc,
            "mfi": float(mfi) if not np.isnan(mfi) else None,
            "obv": float(obv) if not np.isnan(obv) else None,
            "mfi_history": [float(x) if not np.isnan(x) else None for x in mfi_series],
            "obv_history": [float(x) if not np.isnan(x) else None for x in obv_series]
        }
    except Exception as e:
        logger.error(f"Error in volume analysis: {e}")
        return {"signal": "NEUTRAL", "description": "Error in analysis", "mfi": None, "obv": None, "mfi_history": [], "obv_history": []}


def calculate_support_resistance(df: pd.DataFrame, lookback: int = 200) -> Dict[str, Any]:
    """
    Calcola supporti e resistenze avanzati usando il rilevamento di cluster di prezzo.
    """
    if df.empty or len(df) < 20:
        return {}

    try:
        data = df.tail(lookback)
        prices = data['Close'].values
        
        # Use a simple histogram-based clustering to find price levels with high density
        # We'll use 20 bins to find most common price areas
        counts, bin_edges = np.histogram(prices, bins=20)
        
        # Find local maxima in the histogram (clusters)
        clusters = []
        for i in range(1, len(counts) - 1):
            if counts[i] > counts[i-1] and counts[i] > counts[i+1] and counts[i] > (len(prices) * 0.05):
                # The level is the midpoint of the bin
                level = (bin_edges[i] + bin_edges[i+1]) / 2
                clusters.append(level)
        
        current_price = df.iloc[-1]['Close']
        
        # Separate clusters into supports and resistances relative to current price
        supports = sorted([c for c in clusters if c < current_price], reverse=True)
        resistances = sorted([c for c in clusters if c > current_price])
        
        # Pivot points (Standard)
        last_h = df.iloc[-1]['High']
        last_l = df.iloc[-1]['Low']
        last_c = df.iloc[-1]['Close']
        pivot = (last_h + last_l + last_c) / 3
        
        return {
            "support": supports[0] if supports else df['Low'].tail(50).min(),
            "resistance": resistances[0] if resistances else df['High'].tail(50).max(),
            "all_supports": supports[:3],
            "all_resistances": resistances[:3],
            "pivot": pivot
        }

    except Exception as e:
        logger.error(f"Error calculating support/resistance: {str(e)}")
        return {}
