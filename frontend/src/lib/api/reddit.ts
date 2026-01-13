const API_BASE = 'http://localhost:8080/api/v1/reddit';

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
    const response = await fetch(`${API_BASE}/market-sentiment`);
    if (!response.ok) {
        throw new Error('Failed to fetch market sentiment');
    }
    return response.json();
}

export async function getTrendingTickers(limit: number = 20): Promise<TickerMention[]> {
    const response = await fetch(`${API_BASE}/trending?limit=${limit}`);
    if (!response.ok) {
        throw new Error('Failed to fetch trending tickers');
    }
    const data = await response.json();
    return data.tickers;
}

export async function getTickerSentiment(symbol: string): Promise<RedditSentiment> {
    const response = await fetch(`${API_BASE}/sentiment/${symbol}`);
    if (!response.ok) {
        throw new Error(`Failed to fetch sentiment for ${symbol}`);
    }
    return response.json();
}
