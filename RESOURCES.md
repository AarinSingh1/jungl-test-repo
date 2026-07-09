# AWS Resources Usage Documentation

This document outlines where each AWS resource is used throughout the codebase.

## DynamoDB Tables

### 1. acme-inc-2025-prod-user-logs

**Purpose**: Stores all user activity logs including trades, model access, and report generation

**Used in**:
- `utils/logger.py` - `UserActivityLogger` class
  - `log_trade_execution()` - Logs trade executions
  - `log_model_access()` - Logs financial model access
  - `log_report_generation()` - Logs report generation
  - `get_user_logs()` - Retrieves user activity logs

- `services/trading_service.py` - `TradingService` class
  - `execute_trade()` - Logs trades to this table
  - `get_trade_history()` - Reads trade history from this table

- `services/reporting_service.py` - `ReportingService` class
  - `generate_employee_performance_report()` - Reads user activity
  - `generate_team_summary_report()` - Aggregates team activity
  - `_fetch_user_activity()` - Queries user logs

- `services/analytics_service.py` - `AnalyticsService` class
  - `_analyze_user_logs()` - Analyzes user activity patterns
  - `_get_user_activity_summary()` - Gets user activity summaries

- `api/trade_routes.py`
  - `/api/trades/execute` - Writes to this table
  - `/api/trades/history/<user_id>` - Reads from this table

- `api/report_routes.py`
  - `/api/reports/generate/performance/<user_id>` - Reads and writes to this table

### 2. acme-inc-2025-prod-financial-model-results

**Purpose**: Stores results from financial model executions

**Used in**:
- `services/financial_model_service.py` - `FinancialModelService` class
  - `run_financial_model()` - Stores model execution results
  - `_store_result()` - Writes results to this table
  - `get_model_results()` - Retrieves stored model results
  - `validate_trade_against_models()` - Validates trades against stored results

- `services/reporting_service.py` - `ReportingService` class
  - `generate_employee_performance_report()` - Reads model results
  - `generate_team_summary_report()` - Aggregates model performance
  - `_fetch_user_model_results()` - Queries model results

- `services/analytics_service.py` - `AnalyticsService` class
  - `_analyze_model_results()` - Analyzes model performance
  - `_get_user_model_summary()` - Gets user model statistics

- `api/model_routes.py`
  - `/api/models/run` - Writes to this table
  - `/api/models/results/<user_id>/<model_id>` - Reads from this table

- `api/report_routes.py`
  - `/api/reports/generate/performance/<user_id>` - Reads from this table
  - `/api/reports/generate/team` - Reads from this table

## S3 Buckets

### 3. acme-inc-2025-prod-financial-models

**Purpose**: Stores financial model configurations and definitions

**Used in**:
- `services/financial_model_service.py` - `FinancialModelService` class
  - `run_financial_model()` - Fetches models from this bucket
  - `_fetch_model_from_s3()` - Reads model configurations
  - `upload_model_to_s3()` - Uploads new models
  - `get_models_for_symbol()` - Lists models for a given symbol

- `services/trading_service.py` - `TradingService` class
  - `calculate_risk_metrics()` - Accesses models for risk calculation

- `services/analytics_service.py` - `AnalyticsService` class
  - `_analyze_s3_storage()` - Analyzes bucket usage
  - `_get_user_accessed_models()` - Tracks model access

- `utils/logger.py` - `UserActivityLogger` class
  - `log_model_access()` - References bucket in logs

- `api/model_routes.py`
  - `/api/models/run` - Reads from this bucket
  - `/api/models/upload` - Writes to this bucket
  - `/api/models/list/<symbol>` - Lists objects in this bucket

- `api/trade_routes.py`
  - `/api/trades/risk-metrics/<user_id>/<symbol>` - Reads from this bucket

### 4. acme-inc-2025-prod-employee-reports

**Purpose**: Stores generated employee performance and team reports

**Used in**:
- `services/reporting_service.py` - `ReportingService` class
  - `generate_employee_performance_report()` - Uploads reports to this bucket
  - `generate_team_summary_report()` - Uploads team reports
  - `_upload_report_to_s3()` - Writes reports to bucket
  - `list_user_reports()` - Lists reports for a user

- `services/analytics_service.py` - `AnalyticsService` class
  - `_analyze_s3_storage()` - Analyzes bucket usage
  - `_get_user_reports_summary()` - Gets report statistics

- `utils/logger.py` - `UserActivityLogger` class
  - `log_report_generation()` - References bucket in logs

- `api/report_routes.py`
  - `/api/reports/generate/performance/<user_id>` - Writes to this bucket
  - `/api/reports/generate/team` - Writes to this bucket
  - `/api/reports/list/<user_id>` - Lists objects in this bucket

## Cross-Resource Operations

Several operations use multiple AWS resources together:

1. **Trade Execution Flow**:
   - Reads models from `acme-inc-2025-prod-financial-models` (S3)
   - Validates against `acme-inc-2025-prod-financial-model-results` (DynamoDB)
   - Logs execution to `acme-inc-2025-prod-user-logs` (DynamoDB)

2. **Performance Report Generation**:
   - Reads activity from `acme-inc-2025-prod-user-logs` (DynamoDB)
   - Reads results from `acme-inc-2025-prod-financial-model-results` (DynamoDB)
   - Stores report in `acme-inc-2025-prod-employee-reports` (S3)
   - Logs generation to `acme-inc-2025-prod-user-logs` (DynamoDB)

3. **Platform Analytics**:
   - Analyzes all 4 resources to generate comprehensive insights
   - Correlates data across DynamoDB tables and S3 buckets

## Configuration

All resource names are centralized in `config/aws_config.py`:

```python
DYNAMODB_TABLES = {
    'user_logs': 'acme-inc-2025-prod-user-logs',
    'financial_results': 'acme-inc-2025-prod-financial-model-results'
}

S3_BUCKETS = {
    'financial_models': 'acme-inc-2025-prod-financial-models',
    'employee_reports': 'acme-inc-2025-prod-employee-reports'
}
```

This centralized configuration makes it easy to update resource names or add new resources.

