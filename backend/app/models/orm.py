from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, Date, UniqueConstraint
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class UserORM(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="user")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SP500RecommendationORM(Base):
    __tablename__ = "sp500_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), nullable=False)
    recommendation = Column(String(50), nullable=False)
    overall_score = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    execution_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("symbol", "execution_date", name="uq_sp500_symbol_date"),
    )


class EuroStoxx50RecommendationORM(Base):
    __tablename__ = "eurostoxx50_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), nullable=False)
    recommendation = Column(String(50), nullable=False)
    overall_score = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    execution_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("symbol", "execution_date", name="uq_eurostoxx50_symbol_date"),
    )


class SwingPrecisionScanORM(Base):
    __tablename__ = "swing_precision_scans"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String(20), nullable=False)
    status = Column(String(10), nullable=False)
    price = Column(Float, nullable=False)
    sma50 = Column(Float, nullable=False)
    sma200 = Column(Float, nullable=False)
    rsi = Column(Float, nullable=False)
    macd = Column(Float, nullable=False)
    signal = Column(Float, nullable=False)
    stop_loss = Column(Float, nullable=False)
    scan_date = Column(Date, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("ticker", "scan_date", name="uq_swing_ticker_date"),
    )
