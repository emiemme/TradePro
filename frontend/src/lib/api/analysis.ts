import { apiFetch } from './config';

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
    const data = await apiFetch<{ indicators: IndicatorsData }>(`/analysis/${symbol}/indicators`);
    return data.indicators;
}

export async function getValuation(symbol: string): Promise<ValuationData> {
    const data = await apiFetch<{ valuation: ValuationData }>(`/analysis/${symbol}/valuation`);
    return data.valuation;
}

export async function getScore(symbol: string): Promise<ScoreData> {
    const data = await apiFetch<{ scoring: ScoreData }>(`/analysis/${symbol}/score`);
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

    return apiFetch<CompleteAnalysisData>(`/analysis/${symbol}`, {
        method: 'POST',
        body: JSON.stringify(requestBody)
    });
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

    const data = await apiFetch<{ forecast: ForecastData }>(`/analysis/${symbol}/forecast?${params.toString()}`);
    return data.forecast;
}


export interface StockRecommendation {
    symbol: string;
    recommendation: string;
    overall_score: number;
    confidence: number;
    execution_date: string;
}

export async function scanSP500(recommendationType: string = 'ALL'): Promise<StockRecommendation[]> {
    const params = new URLSearchParams();
    if (recommendationType !== 'ALL') {
        params.append('recommendation_filter', recommendationType);
    }
    return apiFetch<StockRecommendation[]>(`/analysis/scan/sp500?${params.toString()}`);
}

export async function scanEurostoxx50(recommendationType: string = 'ALL'): Promise<StockRecommendation[]> {
    const params = new URLSearchParams();
    if (recommendationType !== 'ALL') {
        params.append('recommendation_filter', recommendationType);
    }
    return apiFetch<StockRecommendation[]>(`/analysis/scan/eurostoxx50?${params.toString()}`);
}