"""Tests for Reporting Service"""
import pytest
from unittest.mock import Mock, patch
from services.reporting_service import ReportingService


@pytest.fixture
def reporting_service():
    return ReportingService()


def test_generate_employee_performance_report(reporting_service):
    """
    Test performance report generation
    Should read from: acme-inc-2025-prod-user-logs, acme-inc-2025-prod-financial-model-results
    Should write to: acme-inc-2025-prod-employee-reports
    Should log to: acme-inc-2025-prod-user-logs
    """
    with patch.object(reporting_service, '_fetch_user_activity') as mock_activity, \
         patch.object(reporting_service, '_fetch_user_model_results') as mock_results, \
         patch.object(reporting_service, '_upload_report_to_s3') as mock_upload, \
         patch.object(reporting_service.logger, 'log_report_generation') as mock_log:
        
        mock_activity.return_value = [{'action': 'TRADE_EXECUTION'}]
        mock_results.return_value = [{'model_id': 'test'}]
        mock_upload.return_value = 'reports/user-123/test.json'
        
        result = reporting_service.generate_employee_performance_report('user-123', 'monthly')
        
        assert result['success'] is True
        assert 'acme-inc-2025-prod-employee-reports' in result['report_location']
        mock_activity.assert_called_once()
        mock_results.assert_called_once()
        mock_upload.assert_called_once()
        mock_log.assert_called_once()


def test_list_user_reports(reporting_service):
    """
    Test listing reports from acme-inc-2025-prod-employee-reports
    """
    with patch.object(reporting_service.s3_client, 'list_objects_v2') as mock_list:
        mock_list.return_value = {
            'Contents': [
                {'Key': 'reports/user-123/report1.json', 'Size': 1024, 'LastModified': '2025-10-01'}
            ]
        }
        
        reports = reporting_service.list_user_reports('user-123')
        
        assert len(reports) == 1
        assert 'user-123' in reports[0]['key']
        mock_list.assert_called_once()

