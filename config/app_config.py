"""Application Configuration"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration"""
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', 'False') == 'True'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Trading Configuration
    MAX_TRADE_AMOUNT = 1000000
    MIN_TRADE_AMOUNT = 100
    COMMISSION_RATE = 0.001
    
    # Model Configuration
    DEFAULT_MODEL_VERSION = '1.0.0'
    MODEL_REFRESH_INTERVAL = 3600  # seconds

