"""Financial Model Definitions"""
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel


class FinancialModelInput(BaseModel):
    """Input parameters for financial models"""
    symbol: str
    timeframe: str
    risk_tolerance: float
    investment_amount: float
    model_type: str


class FinancialModelResult(BaseModel):
    """Result from financial model execution"""
    model_id: str
    user_id: str
    timestamp: datetime
    predictions: Dict[str, float]
    confidence_score: float
    recommendations: List[str]
    risk_metrics: Dict[str, float]
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ModelMetadata(BaseModel):
    """Metadata for stored financial models"""
    model_id: str
    model_name: str
    version: str
    created_at: datetime
    s3_key: str
    description: str
    parameters: Dict[str, any]

