"""Trade Models"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Trade(BaseModel):
    """Trade model"""
    trade_id: str
    user_id: str
    symbol: str
    quantity: int
    price: float
    trade_type: str  # BUY or SELL
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    commission: float = 0.0
    status: str = "PENDING"
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Portfolio(BaseModel):
    """Portfolio model"""
    user_id: str
    holdings: dict
    cash_balance: float
    total_value: float
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class MarketData(BaseModel):
    """Market data model"""
    symbol: str
    price: float
    volume: int
    timestamp: datetime
    change_percent: float

