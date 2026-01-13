const API_BASE = 'http://localhost:8080/api/v1/charts';

export interface CandleData {
    date: string;
    open: number;
    high: number;
    low: number;
    close: number;
    volume: number;
}

export interface ChartData {
    symbol: string;
    data: CandleData[];
    data_points: number;
    last_updated: string;
}

export async function getCandlestickData(symbol: string, period: string = '3mo'): Promise<ChartData> {
    const response = await fetch(`${API_BASE}/${symbol}/candlestick?period=${period}`);
    if (!response.ok) {
        throw new Error(`Failed to fetch candlestick data for ${symbol}`);
    }
    return response.json();
}

export async function getChartData(symbol: string, period: string = '2y'): Promise<any> {
    const response = await fetch(`${API_BASE}/${symbol}?period=${period}`);
    if (!response.ok) {
        throw new Error(`Failed to fetch chart data for ${symbol}`);
    }
    return response.json();
}

export async function getIndicatorData(symbol: string, indicator: string, period: string = '2y'): Promise<any> {
    const response = await fetch(`${API_BASE}/${symbol}/indicators/${indicator}?period=${period}`);
    if (!response.ok) {
        throw new Error(`Failed to fetch ${indicator} data for ${symbol}`);
    }
    return response.json();
}
