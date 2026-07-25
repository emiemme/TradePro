import { apiFetch } from './config';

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
    return apiFetch<ChartData>(`/charts/${symbol}/candlestick?period=${period}`);
}

export async function getChartData(symbol: string, period: string = '2y'): Promise<any> {
    return apiFetch<any>(`/charts/${symbol}?period=${period}`);
}

export async function getIndicatorData(symbol: string, indicator: string, period: string = '2y'): Promise<any> {
    return apiFetch<any>(`/charts/${symbol}/indicators/${indicator}?period=${period}`);
}