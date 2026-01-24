from enum import Enum


class TimeFrame(str, Enum):
    DAILY = "1d"
    WEEKLY = "1wk"
    MONTHLY = "1mo"


class IndicatorType(str, Enum):
    RSI = "rsi"
    MACD = "macd"
    BOLLINGER = "bollinger"
    SMA = "sma"
    EMA = "ema"
    STOCHASTIC = "stochastic"


class ValuationMetric(str, Enum):
    PE_RATIO = "pe_ratio"
    FORWARD_PE = "forward_pe"
    PEG_RATIO = "peg_ratio"
    PB_RATIO = "pb_ratio"
    PS_RATIO = "ps_ratio"
    ROE = "roe"
    ROA = "roa"


class ScoringGrade(str, Enum):
    A_PLUS = "A+"
    A = "A"
    B_PLUS = "B+"
    B = "B"
    C_PLUS = "C+"
    C = "C"
    D = "D"
    F = "F"


class ForecastModel(str, Enum):
    LINEAR_REGRESSION = "linear_regression"
    RANDOM_FOREST = "random_forest"
    LSTM = "lstm"


class RecommendationType(str, Enum):
    STRONG_BUY = "STRONG_BUY"
    STRONG_SELL = "STRONG_SELL"
    ALL = "ALL"
