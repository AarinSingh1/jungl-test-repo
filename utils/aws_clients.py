"""AWS Client Utilities"""
import boto3
from botocore.exceptions import ClientError
from config.aws_config import AWS_CLIENT_CONFIG


class AWSClientManager:
    """Manages AWS client connections"""
    
    _dynamodb_client = None
    _dynamodb_resource = None
    _s3_client = None
    _s3_resource = None
    
    @classmethod
    def get_dynamodb_client(cls):
        """Get DynamoDB client (singleton)"""
        if cls._dynamodb_client is None:
            cls._dynamodb_client = boto3.client('dynamodb', **AWS_CLIENT_CONFIG)
        return cls._dynamodb_client
    
    @classmethod
    def get_dynamodb_resource(cls):
        """Get DynamoDB resource (singleton)"""
        if cls._dynamodb_resource is None:
            cls._dynamodb_resource = boto3.resource('dynamodb', **AWS_CLIENT_CONFIG)
        return cls._dynamodb_resource
    
    @classmethod
    def get_s3_client(cls):
        """Get S3 client (singleton)"""
        if cls._s3_client is None:
            cls._s3_client = boto3.client('s3', **AWS_CLIENT_CONFIG)
        return cls._s3_client
    
    @classmethod
    def get_s3_resource(cls):
        """Get S3 resource (singleton)"""
        if cls._s3_resource is None:
            cls._s3_resource = boto3.resource('s3', **AWS_CLIENT_CONFIG)
        return cls._s3_resource


def handle_aws_error(func):
    """Decorator to handle AWS errors"""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            print(f"AWS Error [{error_code}]: {error_message}")
            raise
        except Exception as e:
            print(f"Unexpected error: {str(e)}")
            raise
    return wrapper

