"""Tests for Financial Model Service"""
import pytest
from unittest.mock import Mock, patch
from services.financial_model_service import FinancialModelService


@pytest.fixture
def model_service():
    return FinancialModelService()


def test_run_financial_model(model_service):
    """
    Test model execution
    Should read from: acme-inc-2025-prod-financial-models
    Should write to: acme-inc-2025-prod-financial-model-results
    """
    with patch.object(model_service, '_fetch_model_from_s3') as mock_fetch, \
         patch.object(model_service, '_store_result') as mock_store:
        
        mock_fetch.return_value = {'model_id': 'test', 'version': '1.0'}
        
        result = model_service.run_financial_model(
            user_id='user-123',
            model_id='test-model',
            inputs={'symbol': 'AAPL'}
        )
        
        assert result.model_id == 'test-model'
        assert result.user_id == 'user-123'
        mock_fetch.assert_called_once()
        mock_store.assert_called_once()


def test_upload_model_to_s3(model_service):
    """
    Test model upload to acme-inc-2025-prod-financial-models
    """
    with patch.object(model_service.s3_client, 'put_object') as mock_put:
        model_data = {'name': 'test_model', 'version': '1.0'}
        
        location = model_service.upload_model_to_s3('model-123', model_data)
        
        assert 'acme-inc-2025-prod-financial-models' in location
        assert 'model-123' in location
        mock_put.assert_called_once()

