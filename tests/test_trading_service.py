"""Tests for Trading Service"""
import pytest
from unittest.mock import Mock, patch
from models.trade import Trade
from services.trading_service import TradingService
from datetime import datetime


@pytest.fixture
def trading_service():
    return TradingService()


@pytest.fixture
def sample_trade():
    return Trade(
        trade_id='test-123',
        user_id='user-456',
        symbol='AAPL',
        quantity=100,
        price=150.00,
        trade_type='BUY'
    )


def test_execute_trade(trading_service, sample_trade):
    """
    Test trade execution - should log to acme-inc-2025-prod-user-logs
    """
    with patch.object(trading_service.logger, 'log_trade_execution') as mock_log:
        result = trading_service.execute_trade(sample_trade)
        
        assert result['success'] is True
        assert result['trade']['status'] == 'EXECUTED'
        assert result['logged_to'] == 'acme-inc-2025-prod-user-logs'
        mock_log.assert_called_once()


def test_calculate_risk_metrics(trading_service):
    """
    Test risk calculation - should access acme-inc-2025-prod-financial-models
    """
    with patch.object(trading_service.model_service, 'get_models_for_symbol') as mock_models:
        mock_models.return_value = [{'model_id': 'test-model'}]
        
        metrics = trading_service.calculate_risk_metrics('user-123', 'AAPL')
        
        assert 'symbol' in metrics
        assert metrics['symbol'] == 'AAPL'
        mock_models.assert_called_once_with('AAPL')

