import { apiFetch } from './config';

export interface TickerMention {
    ticker: string;
    count: number;
    sentiment?: number;
}

export interface RedditSentiment {
    ticker: string;
    mentions_count: number;
    average_sentiment: number;
    sentiment_label: 'BULLISH' | 'BEARISH' | 'NEUTRAL';
    recent_mentions: Array<{
        title: string;
        sentiment: number;
        score: number;
    }>;
}

export interface MarketSentiment {
    overall_sentiment: string;
    sentiment_score: number;
    top_tickers: TickerMention[];
    comments_analyzed: number;
    last_updated: string;
}

export async function getMarketSentiment(): Promise<MarketSentiment> {
    return apiFetch<MarketSentiment>('/reddit/market-sentiment');
}

export async function getTrendingTickers(limit: number = 20): Promise<TickerMention[]> {
    const data = await apiFetch<{ tickers: TickerMention[] }>(`/reddit/trending?limit=${limit}`);
    return data.tickers;
}

export async function getTickerSentiment(symbol: string): Promise<RedditSentiment> {
    return apiFetch<RedditSentiment>(`/reddit/sentiment/${symbol}`);
}
