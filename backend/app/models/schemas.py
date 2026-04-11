from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, Dict, List, Any
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"


# Schemas per Chart
class ChartDataResponse(BaseModel):
    symbol: str
    timeframe: str
    data: Dict[str, List[Any]]
    indicators: Optional[Dict[str, List[float]]] = None
    last_updated: datetime


# Schemas per autenticazione
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

    @field_validator('password')
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError('La password deve essere di almeno 8 caratteri')
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserInDB(UserResponse):
    hashed_password: str


# Token payload
class TokenPayload(BaseModel):
    sub: int  # user id
    email: str
    exp: Optional[datetime] = None


# Market Data Schemas
class MarketDataRequest(BaseModel):
    symbol: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    period: str = "2y"


class MarketDataResponse(BaseModel):
    symbol: str
    current_price: float
    price_change: float
    price_change_percent: float
    volume: Optional[int] = None
    market_cap: Optional[float] = None
    high_52w: Optional[float] = None
    low_52w: Optional[float] = None
    pe_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    last_updated: datetime


# Indicator Data Schemas
class VolumeAnalysis(BaseModel):
    mfi: Optional[float] = None
    obv: Optional[float] = None
    volume_anomaly: bool = False
    signal: str = "NEUTRAL"
    description: str = ""

class SupportResistance(BaseModel):
    support: float
    resistance: float
    pivot: float
    all_supports: List[float] = []
    all_resistances: List[float] = []

class NewsItem(BaseModel):
    title: str
    publisher: str
    link: str
    sentiment: float
    published_at: Optional[str] = None

class NewsSentiment(BaseModel):
    average_sentiment: float
    sentiment_label: str
    news_count: int
    news_items: List[NewsItem] = []

class IndicatorData(BaseModel):
    rsi: Optional[float] = None
    rsi_signal: Optional[str] = None  # "overbought", "oversold", "neutral"
    macd: Optional[float] = None
    macd_signal: Optional[str] = None  # "bullish", "bearish", "neutral"
    macd_histogram: Optional[float] = None
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None
    ema_12: Optional[float] = None
    ema_26: Optional[float] = None
    bollinger_upper: Optional[float] = None
    bollinger_middle: Optional[float] = None
    bollinger_lower: Optional[float] = None
    stoch_k: Optional[float] = None
    stoch_d: Optional[float] = None
    williams_r: Optional[float] = None
    atr: Optional[float] = None
    # Volume additions
    mfi: Optional[float] = None
    obv: Optional[float] = None
    volume_anomaly: bool = False
    volume_signal: str = "neutral"


class TechnicalSignals(BaseModel):
    overall: str  # "BUY", "HOLD", "SELL"
    rsi_signal: str
    macd_signal: str
    moving_averages_signal: str
    volume_signal: str


# Valuation Schemas
class ValuationMetrics(BaseModel):
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    ps_ratio: Optional[float] = None
    ev_ebitda: Optional[float] = None
    price_to_book: Optional[float] = None
    price_to_sales: Optional[float] = None
    enterprise_value: Optional[float] = None
    market_cap: Optional[float] = None
    ev_to_revenue: Optional[float] = None
    ev_to_ebitda: Optional[float] = None
    peg_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    dividend_per_share: Optional[float] = None
    payout_ratio: Optional[float] = None
    beta: Optional[float] = None
    price_to_fcf: Optional[float] = None
    current_ratio: Optional[float] = None
    debt_to_equity: Optional[float] = None
    roe: Optional[float] = None
    roa: Optional[float] = None
    profit_margin: Optional[float] = None
    gross_margin: Optional[float] = None
    operating_margin: Optional[float] = None
    net_margin: Optional[float] = None
    revenue_growth: Optional[float] = None
    eps_growth: Optional[float] = None
    revenue_per_share: Optional[float] = None
    eps: Optional[float] = None
    book_value_per_share: Optional[float] = None
    tc200_per_share: Optional[float] = None
    fair_value: Optional[float] = None
    margin_of_safety: Optional[float] = None


# Scoring Schemas
class ScoringResult(BaseModel):
    overall_score: int
    technical_score: int
    valuation_score: int
    sentiment_score: int
    recommendation: str  # "STRONG_BUY", "BUY", "HOLD", "SELL", "STRONG_SELL"
    confidence: float
    key_strengths: List[str]
    key_risks: List[str]
    analysis_summary: str


# Stock Recommendation Schema
class StockRecommendation(BaseModel):
    symbol: str
    recommendation: str
    overall_score: int
    confidence: float
    execution_date: datetime


# Forecast Schemas
class ForecastData(BaseModel):
    symbol: str
    model: str
    forecast_days: int
    dates: List[str]
    predicted_prices: List[float]
    confidence_lower: List[float]
    confidence_upper: List[float]
    expected_return: float
    risk_score: float
    trend_direction: str  # "UP", "DOWN", "SIDEWAYS"


# Analysis Response
class AnalysisResponse(BaseModel):
    symbol: str
    last_price: float
    price_change: float
    price_change_percent: float
    volume: Optional[int] = None
    market_cap: Optional[float] = None
    indicators: IndicatorData
    valuation: Optional[ValuationMetrics] = None
    scoring: Optional[ScoringResult] = None
    forecast: Optional[ForecastData] = None
    support_resistance: Optional[SupportResistance] = None
    volume_analysis: Optional[VolumeAnalysis] = None
    news_sentiment: Optional[NewsSentiment] = None
    last_updated: datetime


# Error Response


class ErrorResponse(BaseModel):


    detail: str


    error_code: Optional[str] = None


    timestamp: datetime = datetime.now()





class SwingPrecisionStatus(str, Enum):


    BUY = "buy"


    HOLD = "hold"





class SwingPrecisionResult(BaseModel):


    ticker: str


    status: SwingPrecisionStatus


    price: float


    sma50: float


    sma200: float


    rsi: float


    macd: float


    signal: float


    stop_loss: float
    current_price: Optional[float] = None
    price_change_percent: Optional[float] = None

