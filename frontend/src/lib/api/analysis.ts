const API_BASE = 'http://localhost:8080/api/v1/analysis';

export interface IndicatorsData {
    rsi?: number;
    rsi_signal?: string;
    macd?: number;
    macd_signal?: string;
    macd_histogram?: number;
    sma_20?: number;
    sma_50?: number;
    sma_200?: number;
    ema_12?: number;
    ema_26?: number;
    bollinger_upper?: number;
    bollinger_middle?: number;
    bollinger_lower?: number;
    stoch_k?: number;
    stoch_d?: number;
    williams_r?: number;
    atr?: number;
}

export interface ValuationData {
    pe_ratio?: number;
    pb_ratio?: number;
    ps_ratio?: number;
    market_cap?: number;
    dividend_yield?: number;
    beta?: number;
    roe?: number;
    profit_margin?: number;
    revenue_growth?: number;
}

export interface ScoreData {
    total_score: number;
    grade: string;
    recommendation: string;
    scores?: {
        fundamental_score: number;
        technical_score: number;
        total_score: number;
    };
    confidence?: number;
}

export interface ForecastData {
    symbol: string;
    model: string;
    forecast_days: number;
    dates: string[];
    predicted_prices: number[];
    confidence_lower: number[];
    confidence_upper: number[];
    expected_return: number;
    risk_score: number;
    trend_direction: string;
}

export async function getIndicators(symbol: string): Promise<IndicatorsData> {
    const response = await fetch(`${API_BASE}/${symbol}/indicators`);
    if (!response.ok) {
        throw new Error(`Failed to fetch indicators for ${symbol}`);
    }
    const data = await response.json();
    return data.indicators;
}

export async function getValuation(symbol: string): Promise<ValuationData> {
    const response = await fetch(`${API_BASE}/${symbol}/valuation`);
    if (!response.ok) {
        throw new Error(`Failed to fetch valuation for ${symbol}`);
    }
    const data = await response.json();
    return data.valuation;
}

export async function getScore(symbol: string): Promise<ScoreData> {
    const response = await fetch(`${API_BASE}/${symbol}/score`);
    if (!response.ok) {
        throw new Error(`Failed to fetch score for ${symbol}`);
    }
    const data = await response.json();
    return data.scoring;
}

export async function getForecast(symbol: string, days: number = 30, model: string = 'trend'): Promise<ForecastData> {
    const response = await fetch(`${API_BASE}/${symbol}/forecast?days=${days}&model=${model}`);
    if (!response.ok) {
        throw new Error(`Failed to fetch forecast for ${symbol}`);
    }
    const data = await response.json();
    return data.forecast;
}
