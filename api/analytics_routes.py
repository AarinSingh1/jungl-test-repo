"""Analytics API Routes"""
from flask import Blueprint, request, jsonify
from services.analytics_service import AnalyticsService

analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')
analytics_service = AnalyticsService()


@analytics_bp.route('/platform', methods=['GET'])
def get_platform_analytics():
    """
    Get comprehensive platform analytics
    Uses ALL AWS resources:
    - acme-inc-2025-prod-user-logs
    - acme-inc-2025-prod-financial-model-results
    - acme-inc-2025-prod-financial-models
    - acme-inc-2025-prod-employee-reports
    """
    try:
        analytics = analytics_service.get_platform_analytics()
        return jsonify(analytics), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@analytics_bp.route('/user/<user_id>', methods=['GET'])
def get_user_analytics(user_id):
    """
    Get comprehensive analytics for a user
    Uses ALL AWS resources:
    - acme-inc-2025-prod-user-logs
    - acme-inc-2025-prod-financial-model-results
    - acme-inc-2025-prod-financial-models
    - acme-inc-2025-prod-employee-reports
    """
    try:
        analytics = analytics_service.get_user_comprehensive_analytics(user_id)
        return jsonify(analytics), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

