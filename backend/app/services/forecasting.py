import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from app.core.logging import logger
from app.core.config import settings


def prepare_features(df: pd.DataFrame, lookback_days: int = 30) -> Tuple[np.ndarray, np.ndarray]:
    """
    Prepara le features per il modello di forecasting.

    Args:
        df: DataFrame con dati OHLCV e indicatori
        lookback_days: Giorni di lookback per le features

    Returns:
        Tuple: (X, y) dove X sono le features e y sono i target
    """
    try:
        if len(df) < lookback_days + 1:
            raise ValueError(f"Insufficient data for {lookback_days} days lookback")

        # Features: utilizziamo prezzo di chiusura e alcuni indicatori
        feature_cols = ['Close']

        # Aggiungi indicatori se disponibili
        indicator_cols = ['rsi', 'macd', 'sma_20', 'sma_50', 'bollinger_upper', 'bollinger_lower']
        available_indicators = [col for col in indicator_cols if col in df.columns]
        feature_cols.extend(available_indicators)

        # Crea dataset con sliding window
        X = []
        y = []

        for i in range(lookback_days, len(df)):
            # Features: ultimi lookback_days valori per ogni colonna
            window_features = []
            for col in feature_cols:
                if col in df.columns:
                    window_data = df[col].iloc[i-lookback_days:i].values
                    window_features.extend(window_data)
                else:
                    # Se la colonna non esiste, usa zeri
                    window_features.extend([0] * lookback_days)

            X.append(window_features)
            # Target: prezzo di chiusura del giorno successivo
            y.append(df['Close'].iloc[i])

        return np.array(X), np.array(y)

    except Exception as e:
        logger.error(f"Error preparing features: {str(e)}")
        raise


def train_linear_regression_model(X: np.ndarray, y: np.ndarray, test_split: float = 0.8) -> Tuple[Any, Any, float, float]:
    """
    Addestra un modello di regressione lineare.

    Args:
        X: Features array
        y: Target array
        test_split: Percentuale per il training set

    Returns:
        Tuple: (modello addestrato, scaler, accuracy_score, mae)
    """
    try:
        # Split train/test
        split_idx = int(len(X) * test_split)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        # Standardizzazione
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        # Training
        model = LinearRegression()
        model.fit(X_train_scaled, y_train)

        # Valutazione
        y_pred = model.predict(X_test_scaled)
        mae = mean_absolute_error(y_test, y_pred)
        
        # Accuracy come 1 - (MAE / prezzo_medio)
        avg_price = np.mean(y_test) if len(y_test) > 0 else 1
        accuracy = max(0, 1 - (mae / avg_price))

        return model, scaler, accuracy, mae

    except Exception as e:
        logger.error(f"Error training linear regression model: {str(e)}")
        raise


def train_random_forest_model(X: np.ndarray, y: np.ndarray, test_split: float = 0.8, n_estimators: int = 100, max_depth: int = 10) -> Tuple[Any, Any, float, float]:
    """
    Addestra un modello Random Forest.

    Args:
        X: Features array
        y: Target array
        test_split: Percentuale per il training set
        n_estimators: Numero di alberi nel Random Forest
        max_depth: Profondità massima degli alberi

    Returns:
        Tuple: (modello addestrato, scaler (None), accuracy_score, mae)
    """
    try:
        # Split train/test
        split_idx = int(len(X) * test_split)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        # Training (Random Forest non richiede standardizzazione)
        model = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=42,
            max_depth=max_depth,
            n_jobs=-1
        )
        model.fit(X_train, y_train)

        # Valutazione
        y_pred = model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        
        # Accuracy come 1 - (MAE / prezzo_medio)
        avg_price = np.mean(y_test) if len(y_test) > 0 else 1
        accuracy = max(0, 1 - (mae / avg_price))

        return model, None, accuracy, mae

    except Exception as e:
        logger.error(f"Error training random forest model: {str(e)}")
        raise


def forecast_prices(
    df: pd.DataFrame, 
    days_ahead: int = 30, 
    model_type: str = 'linear',
    lookback_days: int = 30,
    test_split: float = 0.8,
    n_estimators: int = 100,
    max_depth: int = 10
) -> Dict[str, Any]:
    """
    Genera previsioni dei prezzi utilizzando modelli ML.

    Args:
        df: DataFrame con dati storici e indicatori
        days_ahead: Giorni da prevedere
        model_type: Tipo di modello ('linear', 'rf')
        lookback_days: Giorni di lookback per le features
        test_split: Percentuale di split train/test
        n_estimators: Numero di alberi per Random Forest
        max_depth: Profondità massima per Random Forest

    Returns:
        Dict con previsioni e metriche
    """
    try:
        # Fill NaN values to prevent errors in ML models
        df = df.fillna(0)

        if df.empty or len(df) < lookback_days + 10:
            raise ValueError("Insufficient data for forecasting")

        # Prepara features
        X, y = prepare_features(df, lookback_days)

        if len(X) == 0:
            raise ValueError("Could not prepare features for forecasting")

        # Scegli e addestra modello
        if model_type == 'rf':
            model, scaler, accuracy, mae = train_random_forest_model(X, y, test_split, n_estimators, max_depth)
        else:  # default linear
            model, scaler, accuracy, mae = train_linear_regression_model(X, y, test_split)

        # Genera previsioni future
        last_features = X[-1:].copy()  # Prendi l'ultimo sample (shape: (1, n_features))

        predictions = []
        current_features = last_features.copy()

        # Determina quante colonne di feature ci sono per ogni timestep
        # In prepare_features, abbiamo feature_cols e ognuna ha lookback_days valori
        num_feature_cols = current_features.shape[1] // lookback_days

        for _ in range(days_ahead):
            if scaler is not None:
                scaled_features = scaler.transform(current_features)
                pred = float(model.predict(scaled_features)[0])
            else:
                pred = float(model.predict(current_features)[0])

            predictions.append(pred)

            # Aggiorna la prima serie temporale (corrispondente al prezzo di chiusura 'Close')
            # I primi 'lookback_days' elementi di current_features appartengono a 'Close'
            close_window = current_features[0, :lookback_days]
            new_close_window = np.roll(close_window, -1)
            new_close_window[-1] = pred
            current_features[0, :lookback_days] = new_close_window

        # Genera date future
        last_date = df.index[-1]
        future_dates = [ (last_date + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(1, days_ahead + 1) ]

        # Calcola intervallo di confidenza basato su MAE
        confidence_interval = [mae * 1.96] * days_ahead  # Approssimazione 95% CI

        return {
            'dates': future_dates,
            'predicted_prices': [round(p, 2) for p in predictions],
            'confidence_interval': [round(ci, 2) for ci in confidence_interval],
            'model_accuracy': round(accuracy * 100, 2),
            'model_type': model_type,
            'forecast_period_days': days_ahead,
            'training_data_points': len(X)
        }

    except Exception as e:
        logger.error(f"Error in price forecasting: {str(e)}")
        return {
            'error': str(e),
            'dates': [],
            'predicted_prices': [],
            'confidence_interval': [],
            'model_accuracy': 0,
            'model_type': model_type,
            'forecast_period_days': days_ahead,
            'training_data_points': 0
        }


def simple_trend_forecast(df: pd.DataFrame, days_ahead: int = 30, recent_data_days: int = 90) -> Dict[str, Any]:
    """
    Previsione semplice basata su trend lineare degli ultimi dati.

    Args:
        df: DataFrame con dati storici
        days_ahead: Giorni da prevedere
        recent_data_days: Giorni da usare per calcolare il trend

    Returns:
        Dict con previsioni semplici
    """
    try:
        if df.empty or len(df) < 10:
            raise ValueError("Insufficient data for trend forecast")

        # Usa gli ultimi N giorni per calcolare il trend
        recent_data = df.tail(recent_data_days)
        prices = recent_data['Close'].values
        
        if len(prices) < 2:
             raise ValueError("Not enough data points for trend calculation")

        # Regressione lineare semplice
        X = np.arange(len(prices)).reshape(-1, 1)
        y = prices

        model = LinearRegression()
        model.fit(X, y)

        # Genera previsioni
        future_X = np.arange(len(prices), len(prices) + days_ahead).reshape(-1, 1)
        predictions = model.predict(future_X)

        # Date future
        last_date = df.index[-1]
        future_dates = [ (last_date + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(1, days_ahead + 1) ]

        # Calcola slope del trend
        slope = model.coef_[0]
        trend_direction = "UPWARD" if slope > 0 else "DOWNWARD" if slope < 0 else "FLAT"

        # R-squared come misura di goodness of fit
        r_squared = model.score(X, y)

        return {
            'dates': future_dates,
            'predicted_prices': [round(p, 2) for p in predictions],
            'confidence_interval': None,
            'model_accuracy': round(r_squared * 100, 2),
            'model_type': 'trend_linear',
            'forecast_period_days': days_ahead,
            'trend_direction': trend_direction,
            'trend_slope': round(slope, 4)
        }

    except Exception as e:
        logger.error(f"Error in trend forecast: {str(e)}")
        return {
            'error': str(e),
            'dates': [],
            'predicted_prices': [],
            'model_type': 'trend_linear',
            'forecast_period_days': days_ahead
        }
