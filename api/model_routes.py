"""Financial Model API Routes"""
from flask import Blueprint, request, jsonify
from services.financial_model_service import FinancialModelService
import uuid

model_bp = Blueprint('models', __name__, url_prefix='/api/models')
model_service = FinancialModelService()


@model_bp.route('/run', methods=['POST'])
def run_model():
    """
    Run a financial model
    Reads model from: acme-inc-2025-prod-financial-models (S3)
    Stores results in: acme-inc-2025-prod-financial-model-results (DynamoDB)
    """
    try:
        data = request.json
        
        result = model_service.run_financial_model(
            user_id=data['user_id'],
            model_id=data.get('model_id', 'default_model'),
            inputs=data.get('inputs', {})
        )
        
        return jsonify({
            'success': True,
            'result': result.dict(),
            'stored_in': 'acme-inc-2025-prod-financial-model-results'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@model_bp.route('/results/<user_id>/<model_id>', methods=['GET'])
def get_model_results(user_id, model_id):
    """
    Get model results for a user
    Reads from: acme-inc-2025-prod-financial-model-results
    """
    try:
        results = model_service.get_model_results(user_id, model_id)
        return jsonify({
            'user_id': user_id,
            'model_id': model_id,
            'results': results,
            'source': 'acme-inc-2025-prod-financial-model-results'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@model_bp.route('/upload', methods=['POST'])
def upload_model():
    """
    Upload a new financial model
    Stores in: acme-inc-2025-prod-financial-models (S3)
    """
    try:
        data = request.json
        model_id = data.get('model_id', str(uuid.uuid4()))
        
        s3_location = model_service.upload_model_to_s3(
            model_id=model_id,
            model_data=data.get('model_data', {})
        )
        
        return jsonify({
            'success': True,
            'model_id': model_id,
            'location': s3_location,
            'bucket': 'acme-inc-2025-prod-financial-models'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@model_bp.route('/list/<symbol>', methods=['GET'])
def list_models_for_symbol(symbol):
    """
    List all models for a symbol
    Reads from: acme-inc-2025-prod-financial-models
    """
    try:
        models = model_service.get_models_for_symbol(symbol)
        return jsonify({
            'symbol': symbol,
            'models': models,
            'source': 'acme-inc-2025-prod-financial-models'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

