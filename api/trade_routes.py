"""Trade API Routes"""
from flask import Blueprint, request, jsonify
from models.trade import Trade
from services.trading_service import TradingService
from datetime import datetime
import uuid

trade_bp = Blueprint('trades', __name__, url_prefix='/api/trades')
trading_service = TradingService()


@trade_bp.route('/execute', methods=['POST'])
def execute_trade():
    """
    Execute a trade
    Logs to: acme-inc-2025-prod-user-logs
    """
    try:
        data = request.json
        
        trade = Trade(
            trade_id=str(uuid.uuid4()),
            user_id=data['user_id'],
            symbol=data['symbol'],
            quantity=data['quantity'],
            price=data['price'],
            trade_type=data['trade_type']
        )
        
        result = trading_service.execute_trade(trade)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@trade_bp.route('/history/<user_id>', methods=['GET'])
def get_trade_history(user_id):
    """
    Get trade history for a user
    Reads from: acme-inc-2025-prod-user-logs
    """
    try:
        history = trading_service.get_trade_history(user_id)
        return jsonify({
            'user_id': user_id,
            'trades': history,
            'source': 'acme-inc-2025-prod-user-logs'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@trade_bp.route('/portfolio/<user_id>', methods=['GET'])
def get_portfolio(user_id):
    """Get user portfolio"""
    try:
        portfolio = trading_service.get_portfolio(user_id)
        return jsonify(portfolio.dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@trade_bp.route('/risk-metrics/<user_id>/<symbol>', methods=['GET'])
def get_risk_metrics(user_id, symbol):
    """
    Calculate risk metrics for a symbol
    Uses models from: acme-inc-2025-prod-financial-models
    Logs access to: acme-inc-2025-prod-user-logs
    """
    try:
        metrics = trading_service.calculate_risk_metrics(user_id, symbol)
        return jsonify(metrics), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

