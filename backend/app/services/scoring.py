import numpy as np
from typing import Dict, Any, Tuple
from app.core.logging import logger
from app.models.enums import ScoringGrade


def calculate_buffett_score(symbol: str, fundamentals: Dict[str, Any]) -> float:
    """
    Calcola il Buffett Score basato sui criteri di Warren Buffett.

    Criteri principali:
    - ROE > 15%
    - Debt to Equity < 1
    - P/E ratio ragionevole
    - Margini profitto consistenti
    - Crescita degli utili positiva

    Args:
        symbol: Il simbolo del ticker
        fundamentals: Dict con ratios fondamentali

    Returns:
        Score da 0 a 100
    """
    score = 0
    factors = {}

    try:
        # ROE (Return on Equity) - 25 punti
        roe = fundamentals.get('roe')
        if roe is not None:
            if roe >= 15:
                score += 25
                factors['roe'] = 'excellent'
            elif roe >= 10:
                score += 15
                factors['roe'] = 'good'
            elif roe >= 5:
                score += 5
                factors['roe'] = 'fair'
            else:
                factors['roe'] = 'poor'
        else:
            factors['roe'] = 'no_data'

        # Debt to Equity - 20 punti
        debt_to_equity = fundamentals.get('debt_to_equity')
        if debt_to_equity is not None:
            if debt_to_equity <= 0.5:
                score += 20
                factors['debt_to_equity'] = 'excellent'
            elif debt_to_equity <= 1.0:
                score += 15
                factors['debt_to_equity'] = 'good'
            elif debt_to_equity <= 1.5:
                score += 10
                factors['debt_to_equity'] = 'fair'
            else:
                score += 5
                factors['debt_to_equity'] = 'poor'
        else:
            factors['debt_to_equity'] = 'no_data'

        # P/E Ratio - 15 punti
        pe_ratio = fundamentals.get('pe_ratio')
        if pe_ratio is not None:
            if pe_ratio <= 15:
                score += 15
                factors['pe_ratio'] = 'excellent'
            elif pe_ratio <= 25:
                score += 10
                factors['pe_ratio'] = 'good'
            elif pe_ratio <= 35:
                score += 5
                factors['pe_ratio'] = 'fair'
            else:
                factors['pe_ratio'] = 'expensive'
        else:
            factors['pe_ratio'] = 'no_data'

        # Net Margin - 15 punti
        net_margin = fundamentals.get('net_margin')
        if net_margin is not None:
            if net_margin >= 10:
                score += 15
                factors['net_margin'] = 'excellent'
            elif net_margin >= 5:
                score += 10
                factors['net_margin'] = 'good'
            elif net_margin >= 2:
                score += 5
                factors['net_margin'] = 'fair'
            else:
                factors['net_margin'] = 'poor'
        else:
            factors['net_margin'] = 'no_data'

        # Earnings Growth - 15 punti
        earnings_growth = fundamentals.get('earnings_growth')
        if earnings_growth is not None:
            if earnings_growth >= 10:
                score += 15
                factors['earnings_growth'] = 'excellent'
            elif earnings_growth >= 5:
                score += 10
                factors['earnings_growth'] = 'good'
            elif earnings_growth >= 0:
                score += 5
                factors['earnings_growth'] = 'stable'
            else:
                factors['earnings_growth'] = 'declining'
        else:
            factors['earnings_growth'] = 'no_data'

        # Revenue Growth - 10 punti
        revenue_growth = fundamentals.get('revenue_growth')
        if revenue_growth is not None:
            if revenue_growth >= 10:
                score += 10
                factors['revenue_growth'] = 'excellent'
            elif revenue_growth >= 5:
                score += 7
                factors['revenue_growth'] = 'good'
            elif revenue_growth >= 0:
                score += 3
                factors['revenue_growth'] = 'stable'
            else:
                factors['revenue_growth'] = 'declining'
        else:
            factors['revenue_growth'] = 'no_data'

        return min(100, score), factors

    except Exception as e:
        logger.error(f"Error calculating Buffett score for {symbol}: {str(e)}")
        return 0, {'error': str(e)}


def calculate_piotroski_score(symbol: str, fundamentals: Dict[str, Any], financial_data: Dict[str, Any] = None) -> Tuple[float, Dict[str, Any]]:
    """
    Calcola il Piotroski F-Score (9 punti).

    Criteri:
    1. ROA positivo
    2. CFO positivo
    3. ROA > ROA precedente
    4. CFO > ROA
    5. Debt to Equity diminuito
    6. Current Ratio aumentato
    7. Numero azioni costante
    8. Gross Margin aumentato
    9. Asset Turnover aumentato

    Args:
        symbol: Il simbolo del ticker
        fundamentals: Dict con ratios fondamentali
        financial_data: Dict con dati finanziari aggiuntivi

    Returns:
        Tuple: (score, factors_dict)
    """
    score = 0
    factors = {}

    try:
        # Criterio 1: ROA positivo
        roa = fundamentals.get('roa')
        if roa and roa > 0:
            score += 1
            factors['roa_positive'] = True
        else:
            factors['roa_positive'] = False

        # Per gli altri criteri servirebbero dati finanziari storici
        # che non sono facilmente disponibili da yfinance
        # Per ora restituiamo solo il primo criterio

        factors['note'] = 'Simplified Piotroski score - only ROA criterion implemented'

        return score, factors

    except Exception as e:
        logger.error(f"Error calculating Piotroski score for {symbol}: {str(e)}")
        return 0, {'error': str(e)}


def calculate_technical_score(indicators: Dict[str, Any], signals: Dict[str, str]) -> Tuple[float, Dict[str, Any]]:
    """
    Calcola un punteggio basato sugli indicatori tecnici.

    Args:
        indicators: Dict con valori degli indicatori
        signals: Dict con segnali tecnici

    Returns:
        Tuple: (score, factors_dict)
    """
    score = 0
    factors = {}

    try:
        # RSI (20 punti)
        rsi = indicators.get('rsi')
        if rsi is not None:
            if 30 <= rsi <= 70:
                score += 20
                factors['rsi'] = 'neutral_good'
            elif rsi < 30:
                score += 10
                factors['rsi'] = 'oversold'
            else:  # > 70
                score += 5
                factors['rsi'] = 'overbought'
        else:
            factors['rsi'] = 'no_data'

        # MACD Signal (15 punti)
        macd_signal = signals.get('macd')
        if macd_signal == 'BULLISH':
            score += 15
            factors['macd'] = 'bullish'
        elif macd_signal == 'BEARISH':
            score += 5
            factors['macd'] = 'bearish'
        else:
            score += 10
            factors['macd'] = 'neutral'

        # Moving Averages Crossover (15 punti)
        ma_signal = signals.get('ma_crossover')
        if ma_signal == 'BULLISH':
            score += 15
            factors['ma_crossover'] = 'bullish'
        elif ma_signal == 'BEARISH':
            score += 5
            factors['ma_crossover'] = 'bearish'
        else:
            score += 10
            factors['ma_crossover'] = 'neutral'

        # Bollinger Bands (10 punti)
        bb_signal = signals.get('bollinger')
        if bb_signal == 'NEUTRAL':
            score += 10
            factors['bollinger'] = 'neutral'
        elif bb_signal == 'OVERSOLD':
            score += 7
            factors['bollinger'] = 'oversold'
        else:  # OVERBOUGHT
            score += 3
            factors['bollinger'] = 'overbought'

        # Volatilità (ATR) - 10 punti
        atr = indicators.get('atr')
        if atr is not None:
            # Bassa volatilità è generalmente meglio per investimenti a lungo termine
            if atr < 5:
                score += 10
                factors['volatility'] = 'low'
            elif atr < 10:
                score += 7
                factors['volatility'] = 'moderate'
            else:
                score += 3
                factors['volatility'] = 'high'
        else:
            factors['volatility'] = 'no_data'

        return min(100, score), factors

    except Exception as e:
        logger.error(f"Error calculating technical score: {str(e)}")
        return 0, {'error': str(e)}


def get_overall_score(symbol: str, fundamentals: Dict[str, Any], indicators: Dict[str, Any], signals: Dict[str, str]) -> Dict[str, Any]:
    """
    Calcola il punteggio complessivo combinando fondamentali e tecnici.

    Args:
        symbol: Il simbolo del ticker
        fundamentals: Dict con ratios fondamentali
        indicators: Dict con valori degli indicatori
        signals: Dict con segnali tecnici

    Returns:
        Dict con punteggio totale e breakdown
    """
    try:
        # Punteggio fondamentale (Buffett) - 60%
        buffett_score, buffett_factors = calculate_buffett_score(symbol, fundamentals)

        # Punteggio tecnico - 40%
        tech_score, tech_factors = calculate_technical_score(indicators, signals)

        # Punteggio combinato
        total_score = round((buffett_score * 0.6) + (tech_score * 0.4), 1)

        # Determina il grado
        if total_score >= 85:
            grade = ScoringGrade.A_PLUS
        elif total_score >= 75:
            grade = ScoringGrade.A
        elif total_score >= 65:
            grade = ScoringGrade.B_PLUS
        elif total_score >= 55:
            grade = ScoringGrade.B
        elif total_score >= 45:
            grade = ScoringGrade.C_PLUS
        elif total_score >= 35:
            grade = ScoringGrade.C
        elif total_score >= 25:
            grade = ScoringGrade.D
        else:
            grade = ScoringGrade.F

        # Determina raccomandazione
        if total_score >= 85:
            recommendation = "STRONG_BUY"
        elif total_score >= 70:
            recommendation = "BUY"
        elif total_score >= 55:
            recommendation = "HOLD"
        elif total_score >= 40:
            recommendation = "SELL"
        else:
            recommendation = "STRONG_SELL"

        # Genera punti di forza e rischi
        key_strengths = []
        key_risks = []

        # Analizza fattori fondamentali
        if buffett_factors.get('roe') == 'excellent':
            key_strengths.append("Excellent return on equity")
        elif buffett_factors.get('roe') == 'poor':
            key_risks.append("Poor return on equity")

        if buffett_factors.get('debt_to_equity') == 'excellent':
            key_strengths.append("Low debt to equity ratio")
        elif buffett_factors.get('debt_to_equity') == 'poor':
            key_risks.append("High debt to equity ratio")

        if buffett_factors.get('net_margin') == 'excellent':
            key_strengths.append("Strong net margins")
        elif buffett_factors.get('net_margin') == 'poor':
            key_risks.append("Weak net margins")

        # Analizza fattori tecnici
        if tech_factors.get('rsi') == 'neutral_good':
            key_strengths.append("RSI in neutral range")
        elif tech_factors.get('rsi') == 'overbought':
            key_risks.append("RSI indicates overbought conditions")

        if tech_factors.get('macd') == 'bullish':
            key_strengths.append("Bullish MACD signal")
        elif tech_factors.get('macd') == 'bearish':
            key_risks.append("Bearish MACD signal")

        if tech_factors.get('ma_crossover') == 'bullish':
            key_strengths.append("Bullish moving average crossover")
        elif tech_factors.get('ma_crossover') == 'bearish':
            key_risks.append("Bearish moving average crossover")

        # Genera summary
        analysis_summary = f"Overall score of {total_score}/100 ({grade.value}) based on fundamental analysis (60%) and technical indicators (40%). {recommendation} recommendation based on comprehensive analysis."

        # Restituisci il risultato nel formato corretto per ScoringResult
        return {
            'overall_score': int(round(total_score)),
            'technical_score': int(round(tech_score)),
            'valuation_score': int(round(buffett_score)),
            'sentiment_score': 50,  # Default sentiment score
            'recommendation': recommendation,
            'confidence': min(95, max(60, total_score)),  # Confidence based on score
            'key_strengths': key_strengths,
            'key_risks': key_risks,
            'analysis_summary': analysis_summary
        }

    except Exception as e:
        logger.error(f"Error calculating overall score for {symbol}: {str(e)}")
        return {
            'overall_score': 50,
            'technical_score': 50,
            'valuation_score': 50,
            'sentiment_score': 50,
            'recommendation': 'HOLD',
            'confidence': 50,
            'key_strengths': ['Analysis available'],
            'key_risks': ['Insufficient data for full analysis'],
            'analysis_summary': f"Default analysis due to error: {str(e)}"
        }
