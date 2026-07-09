"""Main Flask Application code"""
from flask import Flask, jsonify
from flask_cors import CORS
from config.app_config import Config
from api.trade_routes import trade_bp
from api.model_routes import model_bp
from api.report_routes import report_bp
from api.analytics_routes import analytics_bp
from api.data_management_routes import data_mgmt_bp


def create_app():
    """Application factory"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Enable CORS
    CORS(app)
    
    # Register blueprints
    app.register_blueprint(trade_bp)
    app.register_blueprint(model_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(data_mgmt_bp)
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'acme-inc-stock-trading-backend',
            'aws_resources': {
                'dynamodb_tables': [
                    'acme-inc-2025-prod-user-logs',
                    'acme-inc-2025-prod-financial-model-results'
                ],
                's3_buckets': [
                    'acme-inc-2025-prod-financial-models',
                    'acme-inc-2025-prod-employee-reports'
                ]
            }
        }), 200
    
    @app.route('/', methods=['GET'])
    def index():
        return jsonify({
            'message': 'ACME Inc Stock Trading Backend API',
            'version': '1.0.0',
            'endpoints': {
                'trades': '/api/trades/*',
                'models': '/api/models/*',
                'reports': '/api/reports/*',
                'analytics': '/api/analytics/*',
                'data_management': '/api/data/*'
            }
        }), 200
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)

