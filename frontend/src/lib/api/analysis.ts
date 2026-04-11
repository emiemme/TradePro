const API_BASE = '/api/v1/analysis';

export interface VolumeAnalysis {
    mfi?: number;
    obv?: number;
    volume_anomaly: boolean;
    signal: string;
    description: string;
}

export interface SupportResistance {
    support: number;
    resistance: number;
    pivot: number;
    all_supports: number[];
    all_resistances: number[];
}

export interface NewsItem {
    title: string;
    publisher: string;
    link: string;
    sentiment: number;
    published_at?: string;
}

export interface NewsSentiment {
    average_sentiment: number;
    sentiment_label: string;
    news_count: number;
    news_items: NewsItem[];
}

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
    mfi?: number;
    obv?: number;
    volume_anomaly?: boolean;
    volume_signal?: string;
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
    overall_score: number;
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

export interface CompleteAnalysisData {
    symbol: string;
    last_price: number;
    price_change: number;
    price_change_percent: number;
    volume?: number;
    market_cap?: number;
    indicators: IndicatorsData;
    valuation?: ValuationData;
    scoring?: ScoreData;
    forecast?: ForecastData;
    support_resistance?: SupportResistance;
    volume_analysis?: VolumeAnalysis;
    news_sentiment?: NewsSentiment;
    last_updated: string;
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

export async function getCompleteAnalysis(
    symbol: string,
    options: {
        period?: string;
        include_forecast?: boolean;
        forecast_days?: number;
        forecast_model?: string;
    } = {}
): Promise<CompleteAnalysisData> {
    const {
        period = '1d',
        include_forecast = true,
        forecast_days = 30,
        forecast_model = 'trend'
    } = options;

    const requestBody = {
        period,
        include_forecast,
        forecast_days,
        forecast_model
    };

    const response = await fetch(`${API_BASE}/${symbol}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
    });

    if (!response.ok) {
        throw new Error(`Failed to fetch complete analysis for ${symbol}`);
    }
    const data = await response.json();
    return data;
}

export async function getForecast(
    symbol: string,
    options: {
        days?: number;
        model?: string;
        lookback_days?: number;
        test_split?: number;
        n_estimators?: number;
        max_depth?: number;
        recent_data_days?: number;
    } = {}
): Promise<ForecastData> {
    const {
        days = 30,
        model = 'trend',
        lookback_days,
        test_split,
        n_estimators,
        max_depth,
        recent_data_days,
    } = options;

    const params = new URLSearchParams({
        days: days.toString(),
        model,
    });

    if (lookback_days) params.append('lookback_days', lookback_days.toString());
    if (test_split) params.append('test_split', test_split.toString());
    if (n_estimators) params.append('n_estimators', n_estimators.toString());
    if (max_depth) params.append('max_depth', max_depth.toString());
    if (recent_data_days) params.append('recent_data_days', recent_data_days.toString());

    const response = await fetch(`${API_BASE}/${symbol}/forecast?${params.toString()}`);
    if (!response.ok) {
        throw new Error(`Failed to fetch forecast for ${symbol}: ${params.toString()}`);
    }
    const data = await response.json();
    return data.forecast;
}


export interface StockRecommendation {
    symbol: string;
    recommendation: string;
    overall_score: number;
    confidence: number;
    execution_date: string; // Changed to string for frontend display
}

export async function scanSP500(recommendationType: string = 'ALL'): Promise<StockRecommendation[]> {
    const params = new URLSearchParams();
    if (recommendationType !== 'ALL') {
        params.append('recommendation_filter', recommendationType);
    }
    const response = await fetch(`${API_BASE}/scan/sp500?${params.toString()}`);
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || `Failed to fetch S&P 500 scan results`);
    }
    const data = await response.json();
    return data;
}

export async function scanEurostoxx50(recommendationType: string = 'ALL'): Promise<StockRecommendation[]> {
    const params = new URLSearchParams();
    if (recommendationType !== 'ALL') {
        params.append('recommendation_filter', recommendationType);
    }
    const response = await fetch(`${API_BASE}/scan/eurostoxx50?${params.toString()}`);
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || `Failed to fetch EuroSTOXX 50 scan results`);
    }
    const data = await response.json();
    return data;
}