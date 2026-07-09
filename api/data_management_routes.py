"""Data Management API Routes"""
from flask import Blueprint, request, jsonify
from services.data_management_service import DataManagementService

data_mgmt_bp = Blueprint('data_management', __name__, url_prefix='/api/data')
data_service = DataManagementService()


@data_mgmt_bp.route('/logs/batch-get', methods=['POST'])
def batch_get_logs():
    """
    Batch get user logs
    Uses: batch_get_item on acme-inc-2025-prod-user-logs
    """
    try:
        data = request.json
        user_ids = data.get('user_ids', [])
        timestamps = data.get('timestamps', [])
        
        results = data_service.batch_get_user_logs(user_ids, timestamps)
        
        return jsonify({
            'success': True,
            'items': results,
            'count': len(results),
            'source': 'acme-inc-2025-prod-user-logs'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/logs/scan', methods=['GET'])
def scan_logs():
    """
    Scan user logs with optional filter
    Uses: scan on acme-inc-2025-prod-user-logs
    """
    try:
        action = request.args.get('action')
        results = data_service.scan_logs_with_pagination(action)
        
        return jsonify({
            'success': True,
            'items': results,
            'count': len(results),
            'source': 'acme-inc-2025-prod-user-logs'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/logs/cleanup/<user_id>', methods=['DELETE'])
def cleanup_old_logs(user_id):
    """
    Delete old logs for a user
    Uses: delete_item on acme-inc-2025-prod-user-logs
    """
    try:
        days = int(request.args.get('days', 90))
        result = data_service.delete_old_logs(user_id, days)
        
        return jsonify({
            'success': True,
            'deleted_count': result['deleted'],
            'source': 'acme-inc-2025-prod-user-logs'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/results/batch-get', methods=['POST'])
def batch_get_results():
    """
    Batch get model results
    Uses: batch_get_item on acme-inc-2025-prod-financial-model-results
    """
    try:
        data = request.json
        keys = data.get('keys', [])
        
        results = data_service.batch_get_model_results(keys)
        
        return jsonify({
            'success': True,
            'items': results,
            'count': len(results),
            'source': 'acme-inc-2025-prod-financial-model-results'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/results/scan-by-confidence', methods=['GET'])
def scan_by_confidence():
    """
    Scan results by confidence range
    Uses: scan on acme-inc-2025-prod-financial-model-results
    """
    try:
        min_conf = float(request.args.get('min', 0.0))
        max_conf = float(request.args.get('max', 1.0))
        
        results = data_service.scan_results_by_confidence(min_conf, max_conf)
        
        return jsonify({
            'success': True,
            'items': results,
            'count': len(results),
            'source': 'acme-inc-2025-prod-financial-model-results'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/results/conditional-update', methods=['PUT'])
def conditional_update():
    """
    Conditionally update model result
    Uses: update_item with condition on acme-inc-2025-prod-financial-model-results
    """
    try:
        data = request.json
        result = data_service.conditional_update_result(
            user_id=data['user_id'],
            timestamp=data['timestamp'],
            new_score=data['new_score'],
            expected_old_score=data['expected_old_score']
        )
        
        return jsonify({
            'success': True,
            'updated': result,
            'source': 'acme-inc-2025-prod-financial-model-results'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/models/list-all', methods=['GET'])
def list_all_models():
    """
    List all models with pagination
    Uses: list_objects_v2 on acme-inc-2025-prod-financial-models
    """
    try:
        models = data_service.list_all_models_paginated()
        
        return jsonify({
            'success': True,
            'models': [{'key': m['Key'], 'size': m['Size']} for m in models],
            'count': len(models),
            'source': 'acme-inc-2025-prod-financial-models'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/models/presigned-url/<model_id>', methods=['GET'])
def get_presigned_url(model_id):
    """
    Generate presigned URL for model
    Uses: generate_presigned_url for acme-inc-2025-prod-financial-models
    """
    try:
        expiration = int(request.args.get('expires', 3600))
        url = data_service.generate_presigned_url_for_model(model_id, expiration)
        
        return jsonify({
            'success': True,
            'url': url,
            'expires_in': expiration,
            'bucket': 'acme-inc-2025-prod-financial-models'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/models/restore/<model_id>', methods=['POST'])
def restore_model(model_id):
    """
    Restore archived model from Glacier
    Uses: restore_object on acme-inc-2025-prod-financial-models
    """
    try:
        result = data_service.restore_archived_model(model_id)
        
        return jsonify({
            'success': True,
            'model_id': model_id,
            'bucket': 'acme-inc-2025-prod-financial-models'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/reports/batch-delete', methods=['DELETE'])
def batch_delete_reports():
    """
    Batch delete old reports
    Uses: delete_objects on acme-inc-2025-prod-employee-reports
    """
    try:
        days = int(request.args.get('days', 365))
        deleted = data_service.batch_delete_old_reports(days)
        
        return jsonify({
            'success': True,
            'deleted': deleted,
            'count': len(deleted),
            'source': 'acme-inc-2025-prod-employee-reports'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/reports/presigned-upload/<path:report_key>', methods=['GET'])
def get_presigned_upload_url(report_key):
    """
    Generate presigned upload URL
    Uses: generate_presigned_url (PUT) for acme-inc-2025-prod-employee-reports
    """
    try:
        url = data_service.generate_presigned_upload_url(report_key)
        
        return jsonify({
            'success': True,
            'upload_url': url,
            'bucket': 'acme-inc-2025-prod-employee-reports'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/reports/byte-range/<path:report_key>', methods=['GET'])
def get_report_range(report_key):
    """
    Get byte range of report
    Uses: get_object with Range on acme-inc-2025-prod-employee-reports
    """
    try:
        start = int(request.args.get('start', 0))
        end = int(request.args.get('end', 1024))
        
        data = data_service.get_report_byte_range(report_key, start, end)
        
        return jsonify({
            'success': True,
            'data': data.decode('utf-8'),
            'range': f'{start}-{end}',
            'source': 'acme-inc-2025-prod-employee-reports'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@data_mgmt_bp.route('/sync/<user_id>', methods=['POST'])
def sync_user_data(user_id):
    """
    Sync user data across all AWS resources
    Uses: All 4 resources - acme-inc-2025-prod-user-logs, 
                           acme-inc-2025-prod-financial-model-results,
                           acme-inc-2025-prod-financial-models,
                           acme-inc-2025-prod-employee-reports
    """
    try:
        result = data_service.sync_user_data_across_resources(user_id)
        
        return jsonify({
            'success': True,
            'sync_result': result,
            'resources_synced': [
                'acme-inc-2025-prod-user-logs',
                'acme-inc-2025-prod-financial-model-results',
                'acme-inc-2025-prod-financial-models',
                'acme-inc-2025-prod-employee-reports'
            ]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

