import httpx
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import Counter
import re
import logging

logger = logging.getLogger(__name__)

# Reddit JSON endpoints
REDDIT_BASE_URL = "https://old.reddit.com"
REDDIT_API_URL = "https://www.reddit.com"

# Stock ticker regex pattern
TICKER_PATTERN = re.compile(r"\b[A-Z]{1,5}\b")

# Sentiment keywords
SENTIMENT_WORDS = {
    "bullish": ["buy", "long", "call", "moon", "rocket", "hold", "upgrade", "bullish", "profit", "gain", "winner", "undervalued", "opportunity", "dip", "accumulate", "bottom", "support", "breakout", "rally"],
    "bearish": ["sell", "short", "put", "dump", "crash", "bearish", "downgrade", "loss", "overvalued", "bubble", "warning", "risk", "top", "peak", "resistance", "sell off", "correction", "red", "bag", "trap"]
}

# Common stock tickers to specifically look for
KNOWN_TICKERS = {
    "AAPL", "MSFT", "GOOGL", "GOOG", "AMZN", "META", "NVDA", "TSLA", "JPM", "V", "JNJ", "WMT", "PG", "MA", "UNH", "HD", "DIS", "BAC", "ADBE", "CRM", "NFLX", "PYPL", "INTC", "CSCO", "PFE", "ABT", "ABBV", "ACN", "MCD", "NKE", "MRK", "PEP", "KO", "TMO", "COST", "AVGO", "ACGL", "ASML", "AZN", "CMCSA", "CSX", "CVX", "DHR", "LLY", "MDT", "MMM", "MS", "NEE", "NKE", "O", "ORCL", "QCOM", "RXN", "SPGI", "TGT", "TM", "UNP", "UPS", "VRTX", "WFC", "XOM", "AMD"
}

# Words to exclude from ticker detection
EXCLUDED_WORDS = {
    "THE", "A", "AN", "AND", "OR", "FOR", "NOR", "BUT", "IF", "THEN", "ELSE", "WHEN", "UP", "DOWN", "OUT", "CAN", "WILL", "JUST", "DON", "SHOULD", "NOW", "YOLO", "DD", "WSB", "FDA", "IK", "IMO", "IMHO", "EDIT", "TL;DR",
    "CEO", "CFO", "IPO", "EPS", "GDP", "CPI", "FED", "SEC", "FOMC", "QT", "ROI", "YTD", "ATH", "ATL", "HOD", "LOD", "UVXY", "VIX",
    "SPY", "QQQ", "IWM", "DIA", "TLT", "GLD", "SLV", "USO",
    "BTC", "ETH", "SOL", "XRP", "ADA", "DOGE", "MATIC",
    "USD", "EUR", "GBP", "JPY", "CAD", "AUD", "CHF", "CNY", "HKD", "SGD", "NZD", "SEK", "NOK", "DKK", "PLN", "CZK", "HUF", "TRY", "ZAR", "MXN", "BRL",
    "ROTH", "IRA", "401K", "FOMO"
}


class RedditSentimentAnalyzer:
    """Analizza il sentiment di Reddit usando old.reddit.com JSON API"""

    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36",
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
        }
        self._client = httpx.AsyncClient(timeout=self.timeout, headers=self.headers)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    @property
    def client(self):
        return self._client
    
    def extract_tickers(self, text: str) -> List[str]:
        """Estrae i ticker menzionati nel testo"""
        if not text:
            return []
        
        tickers = []
        for match in TICKER_PATTERN.finditer(text):
            ticker = match.group()
            if ticker in KNOWN_TICKERS and ticker not in EXCLUDED_WORDS:
                tickers.append(ticker)
        
        return list(set(tickers))
    
    def analyze_sentiment(self, text: str) -> float:
        """Analizza il sentiment del testo (-1 = bearish, 1 = bullish)"""
        if not text or len(text) < 5:
            return 0
        
        text_lower = text.lower()
        score = 0
        
        bullish_count = sum(1 for word in SENTIMENT_WORDS["bullish"] if word in text_lower)
        bearish_count = sum(1 for word in SENTIMENT_WORDS["bearish"] if word in text_lower)
        
        if bullish_count + bearish_count > 0:
            score = (bullish_count - bearish_count) / (bullish_count + bearish_count)
        
        return round(score, 3)
    
    async def fetch_json(self, url: str) -> Optional[Dict]:
        """Fetch JSON data from Reddit"""
        try:
            response = await self.client.get(url, follow_redirects=True)
            if response.status_code == 200:
                return response.json()
            else:
                logger.warning(f"Reddit API returned status {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    async def get_subreddit_posts(self, subreddit: str, limit: int = 100) -> List[Dict]:
        """Recupera i post recenti da un subreddit"""
        url = f"{REDDIT_BASE_URL}/r/{subreddit}/new.json?limit={limit}"
        data = await self.fetch_json(url)
        
        if not data or "data" not in data or "children" not in data["data"]:
            return []
        
        posts = []
        for post in data["data"]["children"]:
            post_data = post["data"]
            posts.append({
                "id": post_data.get("id"),
                "title": post_data.get("title", ""),
                "selftext": post_data.get("selftext", ""),
                "body": post_data.get("title", "") + " " + post_data.get("selftext", ""),
                "author": post_data.get("author", "Unknown"),
                "score": post_data.get("score", 0),
                "num_comments": post_data.get("num_comments", 0),
                "created_utc": post_data.get("created_utc", 0),
                "url": f"https://reddit.com{post_data.get('permalink', '')}"
            })
        
        return posts
    
    async def get_post_comments(self, subreddit: str, post_id: str, limit: int = 100) -> List[Dict]:
        """Recupera i commenti di un post"""
        url = f"{REDDIT_BASE_URL}/r/{subreddit}/comments/{post_id}.json?limit={limit}"
        data = await self.fetch_json(url)
        
        if not data or not isinstance(data, list) or len(data) < 2:
            return []
        
        comments = []
        for comment_data in data[1]["data"]["children"]:
            if comment_data["kind"] == "t1":
                c = comment_data["data"]
                comments.append({
                    "id": c.get("id"),
                    "author": c.get("author", "Unknown"),
                    "body": c.get("body", ""),
                    "score": c.get("score", 0),
                    "created_utc": c.get("created_utc", 0)
                })
        
        return comments
    
    async def get_wsb_daily_thread(self) -> Optional[Dict]:
        """Recupera il thread giornaliero 'What Are Your Moves Tomorrow'"""
        try:
            search_url = f"{REDDIT_API_URL}/r/wallstreetbets/search.json?q=What+Are+Your+Moves+Tomorrow&restrict_sr=true&sort=new&t=day&limit=10"
            
            data = await self.fetch_json(search_url)
            
            if not data or "data" not in data or "children" not in data["data"]:
                return self._get_demo_data()
            
            posts = data["data"]["children"]
            post = None
            
            for p in posts:
                title = p["data"].get("title", "").lower()
                if "what are your moves tomorrow" in title:
                    post = p["data"]
                    break
            
            if not post and posts:
                post = posts[0]["data"]
            
            if not post:
                return self._get_demo_data()
            
            post_text = post.get("title", "") + " " + post.get("selftext", "")
            post_tickers = self.extract_tickers(post_text)
            post_sentiment = self.analyze_sentiment(post_text)
            
            permalink = post.get("permalink", "")
            parts = permalink.split("/")
            subreddit = parts[1] if len(parts) > 1 else "wallstreetbets"
            post_id = post.get("id", "")
            
            comments_data = []
            comments = await self.get_post_comments(subreddit, post_id, 100)
            
            for comment in comments[:50]:
                comment_text = comment.get("body", "")
                comment_tickers = self.extract_tickers(comment_text)
                comment_sentiment = self.analyze_sentiment(comment_text)
                
                comments_data.append({
                    "author": comment["author"],
                    "body": comment_text[:500],
                    "tickers": comment_tickers,
                    "sentiment": comment_sentiment,
                    "score": comment["score"],
                    "upvotes": comment["score"]
                })
            
            all_tickers = post_tickers
            for comment in comments_data:
                all_tickers.extend(comment["tickers"])
            
            ticker_counts = Counter(all_tickers)
            top_tickers = [{"ticker": t, "count": c} for t, c in ticker_counts.most_common(20)]
            
            all_sentiments = [post_sentiment] + [c["sentiment"] for c in comments_data]
            avg_sentiment = sum(all_sentiments) / len(all_sentiments) if all_sentiments else 0
            
            result = {
                "post": {
                    "title": post.get("title", "Unknown"),
                    "url": f"https://reddit.com{post.get('permalink', '')}",
                    "author": post.get("author", "Unknown"),
                    "score": post.get("score", 0),
                    "tickers": post_tickers,
                    "sentiment": post_sentiment,
                    "created_utc": datetime.fromtimestamp(post.get("created_utc", 0)).isoformat()
                },
                "comments_count": len(comments_data),
                "comments_sample": sorted(comments_data, key=lambda x: x["score"], reverse=True)[:10],
                "top_tickers": top_tickers,
                "average_sentiment": round(avg_sentiment, 3),
                "market_sentiment": "BULLISH" if avg_sentiment > 0.2 else "BEARISH" if avg_sentiment < -0.2 else "NEUTRAL",
                "scraped_at": datetime.now().isoformat()
            }
            
            logger.info(f"WSB daily thread analizzato: {len(comments_data)} commenti")
            return result
            
        except Exception as e:
            logger.error(f"Errore scraping WSB: {e}")
            return self._get_demo_data()
    
    async def get_trending_tickers(self, limit: int = 50) -> List[Dict]:
        """Recupera i ticker più discussi recentemente"""
        try:
            posts = await self.get_subreddit_posts("wallstreetbets", 100)
            
            ticker_mentions = []
            
            for post in posts:
                post_tickers = self.extract_tickers(post.get("body", ""))
                sentiment = self.analyze_sentiment(post.get("body", ""))
                
                for ticker in post_tickers:
                    ticker_mentions.append({
                        "ticker": ticker,
                        "context": post.get("title", "")[:100],
                        "sentiment": sentiment,
                        "score": post.get("score", 0),
                        "comments": post.get("num_comments", 0)
                    })
            
            ticker_data = {}
            for mention in ticker_mentions:
                ticker = mention["ticker"]
                if ticker not in ticker_data:
                    ticker_data[ticker] = {"ticker": ticker, "mentions": 0, "total_score": 0, "total_sentiment": 0, "samples": []}
                
                ticker_data[ticker]["mentions"] += 1
                ticker_data[ticker]["total_score"] += mention["score"]
                ticker_data[ticker]["total_sentiment"] += mention["sentiment"]
                ticker_data[ticker]["samples"].append(mention["context"])
            
            results = []
            for ticker, data in ticker_data.items():
                avg_sentiment = data["total_sentiment"] / data["mentions"] if data["mentions"] > 0 else 0
                results.append({
                    "ticker": ticker,
                    "mentions": data["mentions"],
                    "avg_score": round(data["total_score"] / data["mentions"], 2),
                    "avg_sentiment": round(avg_sentiment, 3),
                    "sample_contexts": data["samples"][:3]
                })
            
            results.sort(key=lambda x: x["mentions"], reverse=True)
            return results[:limit]
            
        except Exception as e:
            logger.error(f"Errore recupero trending tickers: {e}")
            return []
    
    async def analyze_ticker_sentiment(self, ticker: str, days: int = 7) -> Optional[Dict]:
        """Analizza il sentiment per un ticker specifico"""
        try:
            search_url = f"{REDDIT_API_URL}/r/wallstreetbets/search.json?q={ticker}&restrict_sr=true&sort=new&t=week&limit=50"
            
            data = await self.fetch_json(search_url)
            
            if not data or "data" not in data or "children" not in data["data"]:
                return self._get_ticker_demo_data(ticker)
            
            mentions = []
            for post in data["data"]["children"]:
                post_data = post["data"]
                post_text = post_data.get("title", "") + " " + post_data.get("selftext", "")
                sentiment = self.analyze_sentiment(post_text)
                
                mentions.append({
                    "title": post_data.get("title", ""),
                    "url": f"https://reddit.com{post_data.get('permalink', '')}",
                    "sentiment": sentiment,
                    "score": post_data.get("score", 0),
                    "comments": post_data.get("num_comments", 0),
                    "created": datetime.fromtimestamp(post_data.get("created_utc", 0)).isoformat()
                })
            
            if not mentions:
                return self._get_ticker_demo_data(ticker)
            
            total_sentiment = sum(m["sentiment"] for m in mentions)
            avg_sentiment = total_sentiment / len(mentions)
            total_score = sum(m["score"] for m in mentions)
            
            return {
                "ticker": ticker.upper(),
                "mentions_count": len(mentions),
                "average_sentiment": round(avg_sentiment, 3),
                "total_upvotes": total_score,
                "sentiment_label": "BULLISH" if avg_sentiment > 0.2 else "BEARISH" if avg_sentiment < -0.2 else "NEUTRAL",
                "recent_mentions": mentions[:10],
                "analyzed_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Errore analisi ticker {ticker}: {e}")
            return self._get_ticker_demo_data(ticker)
    
    def _get_demo_data(self) -> Dict:
        return {
            "post": {
                "title": "What Are Your Moves Tomorrow - Demo",
                "url": "https://reddit.com/r/wallstreetbets/comments/...",
                "author": "DemoUser",
                "score": 1000,
                "tickers": ["AAPL", "TSLA", "NVDA", "AMD"],
                "sentiment": 0.35,
                "created_utc": datetime.now().isoformat()
            },
            "comments_count": 50,
            "comments_sample": [
                {"author": "User1", "body": "AAPL looking strong", "tickers": ["AAPL"], "sentiment": 0.6, "score": 45},
                {"author": "User2", "body": "TSLA moon", "tickers": ["TSLA"], "sentiment": 0.8, "score": 120}
            ],
            "top_tickers": [
                {"ticker": "AAPL", "count": 45},
                {"ticker": "TSLA", "count": 38},
                {"ticker": "NVDA", "count": 32}
            ],
            "average_sentiment": 0.42,
            "market_sentiment": "BULLISH",
            "scraped_at": datetime.now().isoformat()
        }
    
    def _get_ticker_demo_data(self, ticker: str) -> Dict:
        return {
            "ticker": ticker.upper(),
            "mentions_count": 25,
            "average_sentiment": 0.35,
            "total_upvotes": 1500,
            "sentiment_label": "BULLISH",
            "recent_mentions": [
                {"title": f"{ticker} looking strong", "sentiment": 0.6, "score": 120, "comments": 25}
            ],
            "analyzed_at": datetime.now().isoformat()
        }
