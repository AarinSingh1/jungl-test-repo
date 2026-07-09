"""Trading Service - Handles trade execution and portfolio management"""
from datetime import datetime
from typing import Dict, List
from models.trade import Trade, Portfolio
from utils.logger import UserActivityLogger
from services.financial_model_service import FinancialModelService
from config.app_config import Config


class TradingService:
    """Service for executing trades and managing portfolios"""
    
    def __init__(self):
        self.logger = UserActivityLogger()
        self.model_service = FinancialModelService()
        self.commission_rate = Config.COMMISSION_RATE
    
    def execute_trade(self, trade: Trade) -> Dict:
        """
        Execute a trade and log to acme-inc-2025-prod-user-logs
        """
        # Calculate commission
        trade.commission = trade.price * trade.quantity * self.commission_rate
        
        # Validate trade against financial model results
        model_validation = self.model_service.validate_trade_against_models(
            trade.user_id, 
            trade.symbol
        )
        
        # Log the trade execution
        trade_data = {
            'trade_id': trade.trade_id,
            'symbol': trade.symbol,
            'quantity': trade.quantity,
            'price': trade.price,
            'trade_type': trade.trade_type,
            'commission': trade.commission,
            'model_validation': model_validation
        }
        
        self.logger.log_trade_execution(trade.user_id, trade_data)
        
        # Mark trade as executed
        trade.status = "EXECUTED"
        
        return {
            'success': True,
            'trade': trade.dict(),
            'logged_to': 'acme-inc-2025-prod-user-logs'
        }
    
    def get_portfolio(self, user_id: str) -> Portfolio:
        """Get user portfolio"""
        # In a real system, this would fetch from a database
        # Here we just create a dummy portfolio
        return Portfolio(
            user_id=user_id,
            holdings={'AAPL': 100, 'GOOGL': 50, 'MSFT': 75},
            cash_balance=50000.00,
            total_value=150000.00
        )
    
    def get_trade_history(self, user_id: str) -> List[Dict]:
        """
        Get trade history from acme-inc-2025-prod-user-logs
        """
        logs = self.logger.get_user_logs(user_id)
        trades = [log for log in logs if log.get('action') == 'TRADE_EXECUTION']
        return trades
    
    def calculate_risk_metrics(self, user_id: str, symbol: str) -> Dict:
        """Calculate risk metrics using financial models"""
        # Fetch relevant models from S3 bucket
        models = self.model_service.get_models_for_symbol(symbol)
        
        # Log model access
        for model in models:
            self.logger.log_model_access(user_id, model.get('model_id', 'unknown'))
        
        # Calculate metrics
        return {
            'symbol': symbol,
            'volatility': 0.23,
            'beta': 1.15,
            'sharpe_ratio': 1.8,
            'models_used': len(models)
        }

