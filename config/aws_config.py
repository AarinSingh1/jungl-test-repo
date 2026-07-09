"""AWS Configuration and Resource Names"""
import os
from typing import Dict

# AWS Region
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')

# DynamoDB Tables
DYNAMODB_TABLES = {
    'user_logs': 'acme-inc-2025-prod-user-logs',
    'financial_results': 'acme-inc-2025-prod-financial-model-results'
}

# S3 Buckets
S3_BUCKETS = {
    'financial_models': 'acme-inc-2025-prod-financial-models',
    'employee_reports': 'acme-inc-2025-prod-employee-reports'
}


def get_dynamodb_table_name(table_key: str) -> str:
    """Get DynamoDB table name by key"""
    return DYNAMODB_TABLES.get(table_key, '')


def get_s3_bucket_name(bucket_key: str) -> str:
    """Get S3 bucket name by key"""
    return S3_BUCKETS.get(bucket_key, '')


# AWS Client Configuration
AWS_CLIENT_CONFIG = {
    'region_name': AWS_REGION,
    'aws_access_key_id': os.getenv('AWS_ACCESS_KEY_ID'),
    'aws_secret_access_key': os.getenv('AWS_SECRET_ACCESS_KEY')
}

