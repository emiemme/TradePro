import asyncio
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Tuple
import requests
import requests_cache
from app.core.logging import logger
from app.core.config import settings

# Install requests-cache for yfinance
requests_cache.install_cache('yfinance_cache')


async def async_get_stock_data(symbol: str, start_date: Optional[str] = None, end_date: Optional[str] = None, period: str = "2y") -> pd.DataFrame:
    return await asyncio.to_thread(get_stock_data, symbol, start_date, end_date, period)


async def async_get_latest_price(symbol: str) -> Tuple[float, float, float]:
    return await asyncio.to_thread(get_latest_price, symbol)


async def async_get_market_info(symbol: str) -> dict:
    return await asyncio.to_thread(get_market_info, symbol)


async def async_validate_symbol(symbol: str) -> bool:
    return await asyncio.to_thread(validate_symbol, symbol)


async def async_get_sp500_symbols() -> list[str]:
    return await asyncio.to_thread(get_sp500_symbols)


async def async_get_eurostoxx50_symbols() -> list[str]:
    return await asyncio.to_thread(get_eurostoxx50_symbols)


async def async_get_euronext100_symbols() -> list[str]:
    return await asyncio.to_thread(get_euronext100_symbols)


async def async_get_ftsemib_symbols() -> list[str]:
    return await asyncio.to_thread(get_ftsemib_symbols)



def get_stock_data(symbol: str, start_date: Optional[str] = None, end_date: Optional[str] = None, period: str = "2y") -> pd.DataFrame:
    """
    Scarica dati OHLCV per un simbolo specifico utilizzando yfinance.

    Args:
        symbol: Il simbolo del ticker (es. 'AAPL', 'MSFT')
        start_date: Data di inizio nel formato YYYY-MM-DD
        end_date: Data di fine nel formato YYYY-MM-DD
        period: Periodo predefinito se start/end non specificati

    Returns:
        DataFrame con colonne: Open, High, Low, Close, Volume, Adj Close
    """
    try:
        logger.info(f"Downloading data for symbol: {symbol}")

        # Gestione date
        if not start_date:
            start_date = settings.default_start_date
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        # Download dati
        ticker = yf.Ticker(symbol)
        df = ticker.history(start=start_date, end=end_date, interval="1d")

        if df.empty:
            logger.warning(f"No data found for symbol: {symbol}")
            return pd.DataFrame()

        # Pulizia dati
        df.dropna(inplace=True)
        df = df.round(2)

        # Aggiungi colonna Symbol
        df['Symbol'] = symbol

        logger.info(f"Successfully downloaded {len(df)} data points for {symbol}")
        return df

    except Exception as e:
        logger.error(f"Error downloading data for {symbol}: {str(e)}")
        raise Exception(f"Errore nel download dei dati per {symbol}: {str(e)}")


def get_latest_price(symbol: str) -> Tuple[float, float, float]:
    """
    Ottiene l'ultimo prezzo e variazione giornaliera.

    Returns:
        Tuple: (prezzo_corrente, variazione_assoluta, variazione_percentuale)
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        current_price = info.get('currentPrice', 0)
        previous_close = info.get('previousClose', 0)

        if current_price and previous_close:
            price_change = current_price - previous_close
            price_change_percent = (price_change / previous_close) * 100
        else:
            price_change = 0
            price_change_percent = 0

        return current_price, price_change, price_change_percent

    except Exception as e:
        logger.error(f"Error getting latest price for {symbol}: {str(e)}")
        return 0, 0, 0


def get_market_info(symbol: str) -> dict:
    """
    Ottiene informazioni di mercato aggiuntive.

    Returns:
        Dict con informazioni come market cap, volume, etc.
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        return {
            'market_cap': info.get('marketCap'),
            'volume': info.get('volume'),
            'average_volume': info.get('averageVolume'),
            'fifty_two_week_high': info.get('fiftyTwoWeekHigh'),
            'fifty_two_week_low': info.get('fiftyTwoWeekLow'),
            'beta': info.get('beta'),
            'dividend_yield': info.get('dividendYield'),
        }

    except Exception as e:
        logger.error(f"Error getting market info for {symbol}: {str(e)}")
        return {}


def validate_symbol(symbol: str) -> bool:
    """
    Valida se un simbolo esiste sui mercati.

    Returns:
        True se il simbolo è valido, False altrimenti
    """
    try:
        ticker = yf.Ticker(symbol)
        # Prova a ottenere info di base
        info = ticker.info
        return 'symbol' in info or len(info) > 0
    except:
        return False


def get_sp500_symbols() -> list[str]:
    """
    Ottiene la lista dei simboli S&P 500 da Wikipedia.

    Returns:
        Una lista di simboli (stringhe).
    """
    try:
        logger.info("Downloading S&P 500 symbol list from Wikipedia...")
        url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise an exception for HTTP errors
        
        tables = pd.read_html(response.text, attrs={'id': 'constituents'})
        if not tables:
            logger.error("Could not find the S&P 500 constituents table on Wikipedia.")
            return []
        
        df = tables[0]
        # La colonna 'Symbol' contiene i ticker
        symbols = df['Symbol'].tolist()
        
        # Alcuni simboli potrebbero avere un punto (es. 'BRK.B'), che yfinance preferisce come trattino ('BRK-B')
        symbols = [s.replace('.', '-') for s in symbols]
        
        logger.info(f"Successfully downloaded {len(symbols)} S&P 500 symbols.")
        return symbols

    except Exception as e:
        logger.error(f"Error downloading S&P 500 symbols: {str(e)}")
        raise Exception(f"Errore nel download della lista S&P 500: {str(e)}")


def get_eurostoxx50_symbols() -> list[str]:
    """
    Ottiene la lista dei simboli EuroSTOXX 50 da Wikipedia.
    Returns:
        Una lista di simboli (stringhe).
    """
    try:
        logger.info("Downloading EuroSTOXX 50 symbol list from Wikipedia...")
        url = 'https://en.wikipedia.org/wiki/EURO_STOXX_50'
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        tables = pd.read_html(response.text, attrs={'id': 'constituents'})
        if not tables:
            logger.error("Could not find the EuroSTOXX 50 constituents table on Wikipedia.")
            return []
        
        df = tables[0]
        symbols = df['Ticker'].tolist()
        
        logger.info(f"Successfully downloaded {len(symbols)} EuroSTOXX 50 symbols.")
        return symbols
    except Exception as e:
        logger.error(f"Error downloading EuroSTOXX 50 symbols: {str(e)}")
        raise Exception(f"Errore nel download della lista EuroSTOXX 50: {str(e)}")


def get_euronext100_symbols() -> list[str]:
    """
    Ottiene la lista dei simboli Euronext 100 da Wikipedia.
    Returns:
        Una lista di simboli (stringhe).
    """
    try:
        logger.info("Downloading Euronext 100 symbol list from Wikipedia...")
        url = 'https://en.wikipedia.org/wiki/Euronext_100'
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        tables = pd.read_html(response.text, attrs={'id': 'constituents'})
        if not tables:
            logger.error("Could not find the Euronext 100 constituents table on Wikipedia.")
            return []
        
        df = tables[0]
        symbols = df['Ticker'].tolist()
        
        logger.info(f"Successfully downloaded {len(symbols)} Euronext 100 symbols.")
        return symbols
    except Exception as e:
        logger.error(f"Error downloading Euronext 100 symbols: {str(e)}")
        raise Exception(f"Errore nel download della lista Euronext 100: {str(e)}")


def get_ftsemib_symbols() -> list[str]:
    """
    Ottiene la lista dei simboli FTSE MIB da Wikipedia.
    Returns:
        Una lista di simboli (stringhe).
    """
    try:
        logger.info("Downloading FTSE MIB symbol list from Wikipedia...")
        url = 'https://en.wikipedia.org/wiki/FTSE_MIB'
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        tables = pd.read_html(response.text, attrs={'id': 'constituents'})
        if not tables:
            logger.error("Could not find the FTSE MIB constituents table on Wikipedia.")
            return []
        
        df = tables[0]
        # The ticker is in the 'Ticker' columne
        symbols = df['Ticker'].tolist()
                 
        logger.info(f"Successfully downloaded {len(symbols)} FTSE MIB symbols.")
        return symbols
    except Exception as e:
        logger.error(f"Error downloading FTSE MIB symbols: {str(e)}")
        raise Exception(f"Errore nel download della lista FTSE MIB: {str(e)}")