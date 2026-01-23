import yfinance as yf
import numpy as np
from typing import Dict, Any, Optional
from app.core.logging import logger


def calculate_fundamental_ratios(symbol: str) -> Dict[str, Any]:
    """
    Calcola i principali ratios fondamentali per una compagnia.

    Args:
        symbol: Il simbolo del ticker

    Returns:
        Dict con ratios fondamentali
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        ratios = {}

        # Price ratios
        current_price = info.get('currentPrice', 0)
        if current_price > 0:
            # P/E Ratio
            pe_ratio = info.get('trailingPE')
            if pe_ratio:
                ratios['pe_ratio'] = round(pe_ratio, 2)

            # Forward P/E
            forward_pe = info.get('forwardPE')
            if forward_pe:
                ratios['forward_pe'] = round(forward_pe, 2)

            # P/B Ratio
            pb_ratio = info.get('priceToBook')
            if pb_ratio:
                ratios['pb_ratio'] = round(pb_ratio, 2)

            # P/S Ratio
            ps_ratio = info.get('priceToSalesTrailing12Months')
            if ps_ratio:
                ratios['ps_ratio'] = round(ps_ratio, 2)

            # PEG Ratio
            peg_ratio = info.get('pegRatio')
            if peg_ratio:
                ratios['peg_ratio'] = round(peg_ratio, 2)

        # Profitability ratios
        roe = info.get('returnOnEquity')
        if roe:
            ratios['roe'] = round(roe * 100, 2)  # Convert to percentage

        roa = info.get('returnOnAssets')
        if roa:
            ratios['roa'] = round(roa * 100, 2)  # Convert to percentage

        # Margins
        gross_margin = info.get('grossMargins')
        if gross_margin:
            ratios['gross_margin'] = round(gross_margin * 100, 2)

        net_margin = info.get('profitMargins')
        if net_margin:
            ratios['net_margin'] = round(net_margin * 100, 2)

        # Financial health
        debt_to_equity = info.get('debtToEquity')
        if debt_to_equity:
            ratios['debt_to_equity'] = round(debt_to_equity, 2)

        # Growth metrics
        earnings_growth = info.get('earningsQuarterlyGrowth')
        if earnings_growth:
            ratios['earnings_growth'] = round(earnings_growth * 100, 2)

        revenue_growth = info.get('revenueGrowth')
        if revenue_growth:
            ratios['revenue_growth'] = round(revenue_growth * 100, 2)
        
        for key, value in ratios.items():
            if isinstance(value, (float, np.floating)) and np.isnan(value):
                ratios[key] = None

        return ratios

    except Exception as e:
        logger.error(f"Error calculating fundamental ratios for {symbol}: {str(e)}")
        return {}


def calculate_intrinsic_value(symbol: str) -> Dict[str, Any]:
    """
    Calcola il valore intrinseco utilizzando il modello DCF semplificato.

    Args:
        symbol: Il simbolo del ticker

    Returns:
        Dict con valore intrinseco e componenti
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        # Ottieni dati finanziari
        cash_flow = ticker.cashflow
        balance_sheet = ticker.balance_sheet
        income_stmt = ticker.financials

        if cash_flow.empty or income_stmt.empty:
            return {}

        # Free Cash Flow attuale (ultimo anno disponibile)
        try:
            operating_cash_flow = cash_flow.loc['Operating Cash Flow'].iloc[0]
            capital_expenditures = cash_flow.loc['Capital Expenditures'].iloc[0]
            free_cash_flow = operating_cash_flow + capital_expenditures  # CapEx è negativo
        except KeyError:
            logger.warning(f"Could not calculate FCF for {symbol}")
            return {}

        # Crescita stimata (usando crescita degli utili)
        earnings_growth = info.get('earningsQuarterlyGrowth', 0.05)  # Default 5%

        # Numero di periodi di proiezione
        projection_years = 5

        # Sconto rate (WACC approssimato)
        discount_rate = 0.10  # 10%

        # Calcola FCFF proiettati e scontati
        discounted_fcfs = []
        for year in range(1, projection_years + 1):
            projected_fcf = free_cash_flow * (1 + earnings_growth) ** year
            discounted_fcf = projected_fcf / (1 + discount_rate) ** year
            discounted_fcfs.append(discounted_fcf)

        # Valore terminale (metodo Gordon Growth)
        terminal_growth = 0.03  # 3%
        terminal_value = (discounted_fcfs[-1] * (1 + terminal_growth)) / (discount_rate - terminal_growth)
        discounted_terminal_value = terminal_value / (1 + discount_rate) ** projection_years

        # Enterprise Value
        enterprise_value = sum(discounted_fcfs) + discounted_terminal_value

        # Equity Value (sottrai debito, aggiungi cash)
        try:
            total_debt = balance_sheet.loc['Total Debt'].iloc[0]
            cash_and_equivalents = balance_sheet.loc['Cash And Cash Equivalents'].iloc[0]
            equity_value = enterprise_value - total_debt + cash_and_equivalents
        except KeyError:
            equity_value = enterprise_value

        # Numero di azioni
        shares_outstanding = info.get('sharesOutstanding', 0)

        if shares_outstanding > 0:
            intrinsic_value_per_share = equity_value / shares_outstanding
        else:
            intrinsic_value_per_share = 0

        current_price = info.get('currentPrice', 0)

        return {
            'intrinsic_value_per_share': round(intrinsic_value_per_share, 2),
            'current_price': current_price,
            'upside_potential': round(((intrinsic_value_per_share - current_price) / current_price) * 100, 2) if current_price > 0 else 0,
            'dcf_components': {
                'free_cash_flow': round(free_cash_flow, 2),
                'earnings_growth_rate': round(earnings_growth * 100, 2),
                'discount_rate': round(discount_rate * 100, 2),
                'terminal_growth': round(terminal_growth * 100, 2),
                'enterprise_value': round(enterprise_value, 2),
                'equity_value': round(equity_value, 2),
            }
        }

    except Exception as e:
        logger.error(f"Error calculating intrinsic value for {symbol}: {str(e)}")
        return {}


def graham_number(symbol: str) -> Optional[float]:
    """
    Calcola il Graham Number (valore intrinseco secondo Benjamin Graham).

    Formula: Square Root of (22.5 * EPS * Book Value per Share)

    Args:
        symbol: Il simbolo del ticker

    Returns:
        Graham Number o None se non calcolabile
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        eps = info.get('trailingEps')
        book_value_per_share = info.get('bookValue')

        if eps and book_value_per_share and eps > 0 and book_value_per_share > 0:
            graham_number = np.sqrt(22.5 * eps * book_value_per_share)
            return round(graham_number, 2)

        return None

    except Exception as e:
        logger.error(f"Error calculating Graham number for {symbol}: {str(e)}")
        return None


def get_fair_value_assessment(symbol: str) -> Dict[str, Any]:
    """
    Fornisce una valutazione completa del fair value.

    Args:
        symbol: Il simbolo del ticker

    Returns:
        Dict con varie stime di fair value
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        current_price = info.get('currentPrice', 0)
        if current_price == 0:
            return {}

        assessment = {
            'current_price': current_price,
            'valuations': {}
        }

        # Graham Number
        graham = graham_number(symbol)
        if graham:
            assessment['valuations']['graham_number'] = {
                'value': graham,
                'upside': round(((graham - current_price) / current_price) * 100, 2),
                'signal': 'BUY' if graham > current_price * 1.2 else 'HOLD'
            }

        # Intrinsic Value (DCF)
        dcf = calculate_intrinsic_value(symbol)
        if dcf:
            assessment['valuations']['dcf'] = dcf

        # Multiples-based valuation
        fundamentals = calculate_fundamental_ratios(symbol)
        assessment['fundamentals'] = fundamentals

        # Clean NaN values before returning
        for key, value in assessment.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    if isinstance(sub_value, dict):
                        for item_key, item_value in sub_value.items():
                             if isinstance(item_value, (float, np.floating)) and np.isnan(item_value):
                                sub_value[item_key] = None
                    elif isinstance(sub_value, (float, np.floating)) and np.isnan(sub_value):
                        value[sub_key] = None
            elif isinstance(value, (float, np.floating)) and np.isnan(value):
                assessment[key] = None


        return assessment

    except Exception as e:
        logger.error(f"Error in fair value assessment for {symbol}: {str(e)}")
        return {}
