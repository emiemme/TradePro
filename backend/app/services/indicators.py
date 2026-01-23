import pandas_ta as ta
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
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

        # Bollinger Bands - usa periodo adattivo basato sulla lunghezza dei dati
        bb_length = min(20, len(df) - 1) if len(df) > 5 else 5
        bb = ta.bbands(df['Close'], length=bb_length, std=2)
        if bb is not None:
            # Prova diversi nomi di colonna possibili
            bb_cols = bb.columns.tolist()
            upper_col = next((col for col in bb_cols if 'BBU' in col or 'upper' in col.lower()), None)
            middle_col = next((col for col in bb_cols if 'BBM' in col or 'middle' in col.lower()), None)
            lower_col = next((col for col in bb_cols if 'BBL' in col or 'lower' in col.lower()), None)

            if upper_col: df['bollinger_upper'] = bb[upper_col]
            if middle_col: df['bollinger_middle'] = bb[middle_col]
            if lower_col: df['bollinger_lower'] = bb[lower_col]

        # Stochastic Oscillator - usa periodo adattivo
        stoch_length = min(14, len(df) - 1) if len(df) > 5 else 5
        stoch = ta.stoch(df['High'], df['Low'], df['Close'], k=stoch_length, d=3, smooth_k=3)
        if stoch is not None:
            # Prova diversi nomi di colonna possibili
            stoch_cols = stoch.columns.tolist()
            k_col = next((col for col in stoch_cols if 'STOCHk' in col or 'k' in col.lower()), None)
            d_col = next((col for col in stoch_cols if 'STOCHd' in col or 'd' in col.lower()), None)

            if k_col: df['stoch_k'] = stoch[k_col]
            if d_col: df['stoch_d'] = stoch[d_col]

        # Williams %R - usa periodo adattivo
        williams_length = min(14, len(df) - 1) if len(df) > 5 else 5
        williams_result = ta.willr(df['High'], df['Low'], df['Close'], length=williams_length)
        if williams_result is not None:
            df['williams_r'] = williams_result

        # Average True Range (Volatilità) - usa periodo adattivo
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

    Args:
        df: DataFrame con indicatori calcolati

    Returns:
        Dict con ultimi valori degli indicatori
    """
    if df.empty:
        return {}

    try:
        latest = df.iloc[-1]

        # Calculate string signals
        signals = get_technical_signals(df)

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
        }

        # Sostituisce NaN con None per la serializzazione JSON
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
        previous = df.iloc[-2]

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


def calculate_support_resistance(df: pd.DataFrame, lookback_period: int = 50) -> Dict[str, float]:
    """
    Calcola livelli di supporto e resistenza.

    Args:
        df: DataFrame con dati OHLC
        lookback_period: Periodo di lookback per il calcolo

    Returns:
        Dict con livelli di supporto e resistenza
    """
    if df.empty or len(df) < lookback_period:
        return {}

    try:
        recent_data = df.tail(lookback_period)

        # Supporto: minimo dei minimi recenti
        support = recent_data['Low'].min()

        # Resistenza: massimo dei massimi recenti
        resistance = recent_data['High'].max()

        # Pivot point
        last_close = df.iloc[-1]['Close']
        last_high = df.iloc[-1]['High']
        last_low = df.iloc[-1]['Low']

        pivot = (last_high + last_low + last_close) / 3

        return {
            'support': support,
            'resistance': resistance,
            'pivot': pivot,
            'support_level_1': pivot - (last_high - last_low),
            'resistance_level_1': pivot + (last_high - last_low),
        }

    except Exception as e:
        logger.error(f"Error calculating support/resistance: {str(e)}")
        return {}
