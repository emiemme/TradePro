import numpy as np
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from datetime import datetime, date # Import date
from app.models.schemas import (
    MarketDataRequest,
    AnalysisResponse,
    ErrorResponse,
    IndicatorData,
    ValuationMetrics,
    ScoringResult,
    ForecastData,
    StockRecommendation,
    SwingPrecisionResult
)
from app.models.enums import RecommendationType
from app.services.market_data import (
    async_get_stock_data,
    async_get_latest_price,
    async_get_market_info,
    async_validate_symbol,
    async_get_sp500_symbols,
    async_get_eurostoxx50_symbols
)
from app.services.indicators import compute_indicators, get_indicator_summary, get_technical_signals, calculate_support_resistance, get_volume_analysis
from app.services.news import get_news_sentiment_summary
from app.services.valuation import calculate_fundamental_ratios
from app.services.scoring import get_overall_score
from app.services.forecasting import forecast_prices, simple_trend_forecast
from app.services.swing_precision import swing_precision_scan
from app.core.logging import logger
from app.core.exceptions import safe_error_response
from app.services.database import db_service # Import db_service

router = APIRouter()


@router.post("/{symbol}", response_model=AnalysisResponse)
async def analyze_stock(
    symbol: str,
    start_date: Optional[str] = Query(None, description="Data di inizio (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="Data di fine (YYYY-MM-DD)"),
    period: str = Query("2y", description="Periodo (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)"),
    include_forecast: bool = Query(True, description="Includi previsioni"),
    forecast_days: int = Query(30, description="Giorni di previsione"),
    forecast_model: str = Query("trend", description="Modello di previsione (trend, linear, rf)"),
    lookback_days: int = Query(30, description="Giorni di lookback per le features"),
    test_split: float = Query(0.8, description="Percentuale di split train/test", ge=0.1, le=0.9),
    n_estimators: int = Query(100, description="Numero di alberi per Random Forest"),
    max_depth: int = Query(10, description="Profondità massima per Random Forest"),
    recent_data_days: int = Query(90, description="Giorni per il calcolo del trend")
):
    """
    Analizza un simbolo azionario completo con:
    - Dati di mercato attuali
    - Indicatori tecnici
    - Valutazione fondamentale
    - Scoring complessivo
    - Previsioni (opzionale)
    """
    try:
        logger.info(f"Starting comprehensive analysis for symbol: {symbol}")

        # Validazione simbolo
        if not await async_validate_symbol(symbol):
            raise safe_error_response(400, f"Simbolo '{symbol}' non trovato o non valido")

        # 1. Scarica dati di mercato
        df = await async_get_stock_data(symbol, start_date, end_date, period)
        if df.empty:
            raise safe_error_response(404, f"Nessun dato disponibile per il simbolo '{symbol}'")

        # 2. Calcola indicatori tecnici
        df_with_indicators = compute_indicators(df)
        indicators_summary = get_indicator_summary(df_with_indicators)
        technical_signals = get_technical_signals(df_with_indicators)

        # 3. Ottieni prezzo attuale e variazioni
        current_price, price_change, price_change_percent = await async_get_latest_price(symbol)

        # 4. Informazioni di mercato aggiuntive
        market_info = await async_get_market_info(symbol)

        # 5. Valutazione fondamentale
        fundamentals = calculate_fundamental_ratios(symbol)

        # 6. Scoring complessivo
        scoring = get_overall_score(symbol, fundamentals, indicators_summary, technical_signals)

        # 7. NEW: Supporti/Resistenze Avanzati e Volume Analysis
        support_resistance = calculate_support_resistance(df_with_indicators)
        volume_analysis = get_volume_analysis(df_with_indicators)
        
        # 8. NEW: News Sentiment Analysis
        news_sentiment = get_news_sentiment_summary(symbol)

        # 9. Previsioni (se richieste)
        forecast = None
        if include_forecast and len(df) >= 30:
            try:
                if forecast_model == "trend":
                    forecast_result = simple_trend_forecast(df, forecast_days, recent_data_days)
                elif forecast_model in ["linear", "rf"]:
                    forecast_result = forecast_prices(df, days=forecast_days, model=forecast_model, lookback_days=lookback_days, test_split=test_split, n_estimators=n_estimators, max_depth=max_depth)
                else:
                    forecast_result = simple_trend_forecast(df, forecast_days, recent_data_days)

                if forecast_result and 'dates' in forecast_result:
                    # Construct ForecastData with proper field mapping
                    predicted_prices = forecast_result.get('predicted_prices', [])
                    confidence_interval = forecast_result.get('confidence_interval')

                    # Calculate confidence bounds if available
                    if confidence_interval and isinstance(confidence_interval, list) and len(confidence_interval) == len(predicted_prices):
                        confidence_lower = [max(0, p - ci) for p, ci in zip(predicted_prices, confidence_interval)]
                        confidence_upper = [p + ci for p, ci in zip(predicted_prices, confidence_interval)]
                    else:
                        # Default confidence interval based on standard deviation of recent prices
                        recent_prices = df['Close'].tail(30).values
                        std_dev = np.std(recent_prices) if len(recent_prices) > 0 else 1
                        confidence_lower = [max(0, p - std_dev * 0.1) for p in predicted_prices]
                        confidence_upper = [p + std_dev * 0.1 for p in predicted_prices]

                    # Calculate expected return and risk score
                    current_price = df['Close'].iloc[-1] if not df.empty else 0
                    if len(predicted_prices) > 0 and current_price > 0:
                        final_price = predicted_prices[-1]
                        expected_return = ((final_price - current_price) / current_price) * 100
                        risk_score = std_dev / current_price * 100  # Risk as coefficient of variation
                    else:
                        expected_return = 0.0
                        risk_score = 0.0

                    forecast = ForecastData(
                        symbol=symbol.upper(),
                        model=forecast_result.get('model_type', forecast_model),
                        forecast_days=forecast_days,
                        dates=forecast_result.get('dates', []),
                        predicted_prices=predicted_prices,
                        confidence_lower=confidence_lower,
                        confidence_upper=confidence_upper,
                        expected_return=round(expected_return, 2),
                        risk_score=round(risk_score, 2),
                        trend_direction=forecast_result.get('trend_direction', 'SIDEWAYS')
                    )
                else:
                    forecast = None
            except Exception as e:
                logger.warning(f"Forecast failed for {symbol}: {str(e)}")
                forecast = None

        # 8. Prepara risposta
        response = AnalysisResponse(
            symbol=symbol.upper(),
            last_price=current_price,
            price_change=price_change,
            price_change_percent=price_change_percent,
            volume=market_info.get('volume'),
            market_cap=market_info.get('market_cap'),
            indicators=IndicatorData(**indicators_summary),
            valuation=ValuationMetrics(**fundamentals) if fundamentals else None,
            scoring=ScoringResult(**scoring) if scoring else None,
            forecast=forecast,
            support_resistance=support_resistance,
            volume_analysis=volume_analysis,
            news_sentiment=news_sentiment,
            last_updated=datetime.now()
        )

        logger.info(f"Analysis completed successfully for {symbol}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed for symbol '{symbol}': {str(e)}"
        )


@router.get("/scan/swing-precision", response_model=List[SwingPrecisionResult])
async def scan_swing_precision():
    """
    Scans stocks using the Swing Precision algorithm to find potential buy signals.
    """
    try:
        results = await swing_precision_scan()
        return results
    except Exception as e:
        logger.error(f"Error during Swing Precision scan: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Swing Precision scan failed: {str(e)}"
        )


@router.get("/scan/swing-precision/{scan_date}", response_model=List[SwingPrecisionResult])
async def get_swing_precision_by_date(scan_date: date):
    """
    Gets the saved Swing Precision scan results for a specific date.
    """
    try:
        results = await db_service.get_swing_precision_scan_by_date(scan_date)
        if not results:
            logger.warning(f"No Swing Precision scan found for date: {scan_date}")
            return []
        return results
    except Exception as e:
        logger.error(f"Error getting Swing Precision scan for {scan_date}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get scan results for {scan_date}: {str(e)}"
        )



@router.get("/scan/sp500", response_model=List[StockRecommendation])
async def scan_sp500(
    limit: int = Query(500, description="Limit the number of symbols to scan to avoid long requests."),
    recommendation_filter: Optional[RecommendationType] = Query(RecommendationType.ALL, description="Filter by recommendation type (STRONG_BUY, STRONG_SELL, ALL)"),
    force_rescan: bool = Query(False, description="Force a rescan of S&P 500 symbols, bypassing cache.")
):
    """
    Scans the S&P 500 for stocks with STRONG_BUY or STRONG_SELL recommendations.
    """
    try:
        current_datetime = datetime.now()
        
        # 1. Try to load from cache (database)
        if not force_rescan:
            cached_recommendations = await db_service.get_sp500_recommendations(current_datetime)
            if cached_recommendations:
                logger.info(f"Loaded {len(cached_recommendations)} S&P 500 recommendations from cache for {current_datetime}.")
                
                # Apply filter to cached results
                filtered_cached_results = [
                    rec for rec in cached_recommendations
                    if recommendation_filter == RecommendationType.ALL or rec.recommendation == recommendation_filter.value
                ]
                return filtered_cached_results
        
        # 2. If not in cache or force_rescan, perform a new scan
        logger.info("Starting S&P 500 scan...")
        symbols = await async_get_sp500_symbols()
        if not symbols:
            raise safe_error_response(404, "Impossibile recuperare la lista dei simboli S&P 500.")

        scanned_symbols = symbols[:limit]
        
        raw_results = [] # Store all scanned results before filtering for saving to DB

        for symbol in scanned_symbols:
            try:
                df = await async_get_stock_data(symbol, period="1y")
                if df.empty:
                    logger.warning(f"No data for {symbol}, skipping.")
                    continue

                df_with_indicators = compute_indicators(df)
                indicators = get_indicator_summary(df_with_indicators)
                signals = get_technical_signals(df_with_indicators)
                fundamentals = calculate_fundamental_ratios(symbol)

                scoring = get_overall_score(symbol, fundamentals, indicators, signals)

                if scoring and scoring.get('recommendation') in ["STRONG_BUY","BUY", "STRONG_SELL"]:
                    recommendation = StockRecommendation(
                        symbol=symbol.upper(),
                        recommendation=scoring['recommendation'],
                        overall_score=scoring['overall_score'],
                        confidence=scoring['confidence'],
                        execution_date=current_datetime # Add execution date
                    )
                    raw_results.append(recommendation)
            except Exception as e:
                logger.warning(f"Could not analyze symbol {symbol} during S&P 500 scan: {str(e)}")
                continue
        
        # 3. Save new results to database
        await db_service.save_sp500_recommendations(raw_results, current_datetime)

        # 4. Apply filter to raw results before returning
        filtered_results = [
            rec for rec in raw_results
            if recommendation_filter == RecommendationType.ALL or rec.recommendation == recommendation_filter.value
        ]
        
        logger.info(f"S&P 500 scan completed. Found {len(filtered_results)} recommendations (after filter).")
        return filtered_results

    except Exception as e:
        logger.error(f"Error during S&P 500 scan: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"S&P 500 scan failed: {str(e)}"
        )


@router.get("/scan/eurostoxx50", response_model=List[StockRecommendation])
async def scan_eurostoxx50(
    limit: int = Query(50, description="Limit the number of symbols to scan to avoid long requests."),
    recommendation_filter: Optional[RecommendationType] = Query(RecommendationType.ALL, description="Filter by recommendation type (STRONG_BUY, STRONG_SELL, ALL)"),
    force_rescan: bool = Query(False, description="Force a rescan of EuroSTOXX 50 symbols, bypassing cache.")
):
    """
    Scans the EuroSTOXX 50 for stocks with STRONG_BUY or STRONG_SELL recommendations.
    """
    try:
        current_datetime = datetime.now()
        
        # 1. Try to load from cache (database)
        if not force_rescan:
            cached_recommendations = await db_service.get_eurostoxx50_recommendations(current_datetime)
            if cached_recommendations:
                logger.info(f"Loaded {len(cached_recommendations)} EuroSTOXX 50 recommendations from cache for {current_datetime}.")
                
                # Apply filter to cached results
                filtered_cached_results = [
                    rec for rec in cached_recommendations
                    if recommendation_filter == RecommendationType.ALL or rec.recommendation == recommendation_filter.value
                ]
                return filtered_cached_results
        
        # 2. If not in cache or force_rescan, perform a new scan
        logger.info("Starting EuroSTOXX 50 scan...")
        symbols = await async_get_eurostoxx50_symbols()
        if not symbols:
            raise safe_error_response(404, "Impossibile recuperare la lista dei simboli EuroSTOXX 50.")

        scanned_symbols = symbols[:limit]
        
        raw_results = [] # Store all scanned results before filtering for saving to DB

        for symbol in scanned_symbols:
            try:
                df = await async_get_stock_data(symbol, period="1y")
                if df.empty:
                    logger.warning(f"No data for {symbol}, skipping.")
                    continue

                df_with_indicators = compute_indicators(df)
                indicators = get_indicator_summary(df_with_indicators)
                signals = get_technical_signals(df_with_indicators)
                fundamentals = calculate_fundamental_ratios(symbol)

                scoring = get_overall_score(symbol, fundamentals, indicators, signals)

                if scoring and scoring.get('recommendation') in ["STRONG_BUY","BUY", "STRONG_SELL"]:
                    recommendation = StockRecommendation(
                        symbol=symbol.upper(),
                        recommendation=scoring['recommendation'],
                        overall_score=scoring['overall_score'],
                        confidence=scoring['confidence'],
                        execution_date=current_datetime # Add execution date
                    )
                    raw_results.append(recommendation)
            except Exception as e:
                logger.warning(f"Could not analyze symbol {symbol} during EuroSTOXX 50 scan: {str(e)}")
                continue
        
        # 3. Save new results to database
        await db_service.save_eurostoxx50_recommendations(raw_results, current_datetime)

        # 4. Apply filter to raw results before returning
        filtered_results = [
            rec for rec in raw_results
            if recommendation_filter == RecommendationType.ALL or rec.recommendation == recommendation_filter.value
        ]
        
        logger.info(f"EuroSTOXX 50 scan completed. Found {len(filtered_results)} recommendations (after filter).")
        return filtered_results

    except Exception as e:
        logger.error(f"Error during EuroSTOXX 50 scan: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"EuroSTOXX 50 scan failed: {str(e)}"
        )


@router.get("/{symbol}/indicators")
async def get_stock_indicators(
    symbol: str,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    period: str = Query("2y")
):
    """
    Restituisce solo gli indicatori tecnici per un simbolo.
    """
    try:
        logger.info(f"Getting indicators for symbol: {symbol}")

        if not await async_validate_symbol(symbol):
            raise safe_error_response(400, f"Simbolo non valido '{symbol}'")

        df = await async_get_stock_data(symbol, start_date, end_date, period)
        if df.empty:
            raise safe_error_response(404, f"Nessun dato per '{symbol}'")

        df_with_indicators = compute_indicators(df)
        indicators = get_indicator_summary(df_with_indicators)
        signals = get_technical_signals(df_with_indicators)

        return {
            "symbol": symbol.upper(),
            "indicators": indicators,
            "signals": signals,
            "data_points": len(df),
            "last_updated": datetime.now().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise safe_error_response(500, f"Impossibile ottenere gli indicatori per '{symbol}'", e)


@router.get("/{symbol}/valuation")
async def get_stock_valuation(symbol: str):
    """
    Restituisce la valutazione fondamentale per un simbolo.
    """
    try:
        logger.info(f"Getting valuation for symbol: {symbol}")

        if not await async_validate_symbol(symbol):
            raise safe_error_response(400, f"Simbolo non valido '{symbol}'")

        fundamentals = calculate_fundamental_ratios(symbol)
        current_price, _, _ = await async_get_latest_price(symbol)

        return {
            "symbol": symbol.upper(),
            "current_price": current_price,
            "valuation": fundamentals,
            "last_updated": datetime.now().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise safe_error_response(500, f"Impossibile ottenere la valutazione per '{symbol}'", e)


@router.get("/{symbol}/score")
async def get_stock_score(
    symbol: str,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    period: str = Query("2y")
):
    """
    Restituisce lo scoring complessivo per un simbolo.
    """
    try:
        logger.info(f"Getting score for symbol: {symbol}")

        if not await async_validate_symbol(symbol):
            raise safe_error_response(400, f"Simbolo non valido '{symbol}'")

        df = await async_get_stock_data(symbol, start_date, end_date, period)
        if df.empty:
            raise safe_error_response(404, f"Nessun dato per '{symbol}'")

        df_with_indicators = compute_indicators(df)
        indicators = get_indicator_summary(df_with_indicators)
        signals = get_technical_signals(df_with_indicators)
        fundamentals = calculate_fundamental_ratios(symbol)

        scoring = get_overall_score(symbol, fundamentals, indicators, signals)

        return {
            "symbol": symbol.upper(),
            "scoring": scoring,
            "last_updated": datetime.now().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise safe_error_response(500, f"Impossibile ottenere lo score per '{symbol}'", e)


@router.get("/{symbol}/forecast")
async def get_stock_forecast(
    symbol: str,
    days: int = Query(30, description="Giorni di previsione"),
    model: str = Query("trend", description="Modello (trend, linear, rf)"),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    period: str = Query("2y"),
    lookback_days: int = Query(30, description="Giorni di lookback per le features"),
    test_split: float = Query(0.8, description="Percentuale di split train/test", ge=0.1, le=0.9),
    n_estimators: int = Query(100, description="Numero di alberi per Random Forest"),
    max_depth: int = Query(10, description="Profondità massima per Random Forest"),
    recent_data_days: int = Query(90, description="Giorni per il calcolo del trend")
):
    """
    Restituisce le previsioni per un simbolo.
    """
    try:
        logger.info(f"Getting forecast for symbol: {symbol}")

        if not await async_validate_symbol(symbol):
            raise safe_error_response(400, f"Simbolo non valido '{symbol}'")

        df = await async_get_stock_data(symbol, start_date, end_date, period)
        if df.empty or len(df) < 30:
            raise safe_error_response(400, f"Dati insufficienti per le previsioni su '{symbol}' (necessari almeno 30 punti dato)")

        if model == "trend":
            forecast = simple_trend_forecast(df, days, recent_data_days)
        elif model in ["linear", "rf"]:
            forecast = forecast_prices(df, days, model, lookback_days, test_split, n_estimators, max_depth)
        else:
            forecast = simple_trend_forecast(df, days, recent_data_days)

        return {
            "symbol": symbol.upper(),
            "forecast": forecast,
            "last_updated": datetime.now().isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        raise safe_error_response(500, f"Impossibile generare la previsione per '{symbol}'", e)