"""Reporting API Routes"""
from flask import Blueprint, request, jsonify
from services.reporting_service import ReportingService

report_bp = Blueprint('reports', __name__, url_prefix='/api/reports')
reporting_service = ReportingService()


@report_bp.route('/generate/performance/<user_id>', methods=['POST'])
def generate_performance_report(user_id):
    """
    Generate employee performance report
    Reads from: acme-inc-2025-prod-user-logs, acme-inc-2025-prod-financial-model-results
    Stores in: acme-inc-2025-prod-employee-reports
    Logs to: acme-inc-2025-prod-user-logs
    """
    try:
        data = request.json
        period = data.get('period', 'monthly')
        
        result = reporting_service.generate_employee_performance_report(user_id, period)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@report_bp.route('/generate/team', methods=['POST'])
def generate_team_report():
    """
    Generate team summary report
    Reads from: acme-inc-2025-prod-user-logs, acme-inc-2025-prod-financial-model-results
    Stores in: acme-inc-2025-prod-employee-reports
    """
    try:
        data = request.json
        team_ids = data.get('team_ids', [])
        
        result = reporting_service.generate_team_summary_report(team_ids)
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@report_bp.route('/list/<user_id>', methods=['GET'])
def list_user_reports(user_id):
    """
    List all reports for a user
    Reads from: acme-inc-2025-prod-employee-reports
    """
    try:
        reports = reporting_service.list_user_reports(user_id)
        
        return jsonify({
            'user_id': user_id,
            'reports': reports,
            'source': 'acme-inc-2025-prod-employee-reports'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

