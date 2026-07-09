"""Data Management Service - Advanced AWS operations for data cleanup and maintenance"""
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from utils.aws_clients import AWSClientManager, handle_aws_error
from config.aws_config import DYNAMODB_TABLES, S3_BUCKETS
from boto3.dynamodb.conditions import Key, Attr


class DataManagementService:
    """Service for advanced data management operations across all AWS resources"""
    
    def __init__(self):
        self.dynamodb = AWSClientManager.get_dynamodb_resource()
        self.dynamodb_client = AWSClientManager.get_dynamodb_client()
        self.s3_client = AWSClientManager.get_s3_client()
        
        # DynamoDB tables
        self.user_logs_table = self.dynamodb.Table(DYNAMODB_TABLES['user_logs'])
        self.results_table = self.dynamodb.Table(DYNAMODB_TABLES['financial_results'])
        
        # S3 buckets
        self.models_bucket = S3_BUCKETS['financial_models']
        self.reports_bucket = S3_BUCKETS['employee_reports']
    
    # ========== DynamoDB Operations on acme-inc-2025-prod-user-logs ==========
    
    @handle_aws_error
    def batch_get_user_logs(self, user_ids: List[str], timestamps: List[str]) -> List[Dict]:
        """Batch get multiple user logs from acme-inc-2025-prod-user-logs"""
        keys = [{'user_id': uid, 'timestamp': ts} for uid, ts in zip(user_ids, timestamps)]
        
        response = self.dynamodb_client.batch_get_item(
            RequestItems={
                DYNAMODB_TABLES['user_logs']: {
                    'Keys': keys
                }
            }
        )
        return response.get('Responses', {}).get(DYNAMODB_TABLES['user_logs'], [])
    
    @handle_aws_error
    def batch_write_user_logs(self, log_entries: List[Dict]):
        """Batch write user logs to acme-inc-2025-prod-user-logs"""
        with self.user_logs_table.batch_writer() as batch:
            for entry in log_entries:
                batch.put_item(Item=entry)
        
        return {'written': len(log_entries)}
    
    @handle_aws_error
    def scan_logs_with_pagination(self, filter_action: Optional[str] = None):
        """Scan user logs with pagination from acme-inc-2025-prod-user-logs"""
        scan_kwargs = {}
        
        if filter_action:
            scan_kwargs['FilterExpression'] = Attr('action').eq(filter_action)
        
        all_items = []
        last_evaluated_key = None
        
        while True:
            if last_evaluated_key:
                scan_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = self.user_logs_table.scan(**scan_kwargs)
            all_items.extend(response.get('Items', []))
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        return all_items
    
    @handle_aws_error
    def query_logs_with_filter(self, user_id: str, action_type: str):
        """Query user logs with filter from acme-inc-2025-prod-user-logs"""
        response = self.user_logs_table.query(
            KeyConditionExpression=Key('user_id').eq(user_id),
            FilterExpression=Attr('action').eq(action_type)
        )
        return response.get('Items', [])
    
    @handle_aws_error
    def delete_old_logs(self, user_id: str, days_old: int = 90):
        """Delete old log entries from acme-inc-2025-prod-user-logs"""
        cutoff_date = (datetime.utcnow() - timedelta(days=days_old)).isoformat()
        
        # Query old logs
        response = self.user_logs_table.query(
            KeyConditionExpression=Key('user_id').eq(user_id),
            FilterExpression=Attr('timestamp').lt(cutoff_date)
        )
        
        deleted_count = 0
        for item in response.get('Items', []):
            self.user_logs_table.delete_item(
                Key={
                    'user_id': item['user_id'],
                    'timestamp': item['timestamp']
                }
            )
            deleted_count += 1
        
        return {'deleted': deleted_count}
    
    @handle_aws_error
    def get_item_with_projection(self, user_id: str, timestamp: str, attributes: List[str]):
        """Get specific attributes from user log using projection in acme-inc-2025-prod-user-logs"""
        response = self.user_logs_table.get_item(
            Key={'user_id': user_id, 'timestamp': timestamp},
            ProjectionExpression=', '.join(attributes)
        )
        return response.get('Item')
    
    # ========== DynamoDB Operations on acme-inc-2025-prod-financial-model-results ==========
    
    @handle_aws_error
    def batch_get_model_results(self, keys: List[Dict[str, str]]):
        """Batch get model results from acme-inc-2025-prod-financial-model-results"""
        response = self.dynamodb_client.batch_get_item(
            RequestItems={
                DYNAMODB_TABLES['financial_results']: {
                    'Keys': keys
                }
            }
        )
        return response.get('Responses', {}).get(DYNAMODB_TABLES['financial_results'], [])
    
    @handle_aws_error
    def scan_results_by_confidence(self, min_confidence: float, max_confidence: float):
        """Scan model results by confidence range from acme-inc-2025-prod-financial-model-results"""
        response = self.results_table.scan(
            FilterExpression=Attr('confidence_score').between(str(min_confidence), str(max_confidence))
        )
        return response.get('Items', [])
    
    @handle_aws_error
    def query_results_with_pagination(self, user_id: str):
        """Query model results with pagination from acme-inc-2025-prod-financial-model-results"""
        all_items = []
        last_evaluated_key = None
        
        while True:
            query_kwargs = {
                'KeyConditionExpression': Key('user_id').eq(user_id)
            }
            
            if last_evaluated_key:
                query_kwargs['ExclusiveStartKey'] = last_evaluated_key
            
            response = self.results_table.query(**query_kwargs)
            all_items.extend(response.get('Items', []))
            
            last_evaluated_key = response.get('LastEvaluatedKey')
            if not last_evaluated_key:
                break
        
        return all_items
    
    @handle_aws_error
    def conditional_update_result(self, user_id: str, timestamp: str, new_score: float, expected_old_score: float):
        """Conditionally update model result in acme-inc-2025-prod-financial-model-results"""
        response = self.results_table.update_item(
            Key={'user_id': user_id, 'timestamp': timestamp},
            UpdateExpression='SET confidence_score = :new_score',
            ConditionExpression=Attr('confidence_score').eq(str(expected_old_score)),
            ExpressionAttributeValues={':new_score': str(new_score)},
            ReturnValues='ALL_NEW'
        )
        return response.get('Attributes')
    
    @handle_aws_error
    def atomic_counter_increment(self, user_id: str, timestamp: str, counter_field: str):
        """Atomically increment counter in acme-inc-2025-prod-financial-model-results"""
        response = self.results_table.update_item(
            Key={'user_id': user_id, 'timestamp': timestamp},
            UpdateExpression=f'ADD {counter_field} :inc',
            ExpressionAttributeValues={':inc': 1},
            ReturnValues='UPDATED_NEW'
        )
        return response.get('Attributes')
    
    # ========== S3 Operations on acme-inc-2025-prod-financial-models ==========
    
    @handle_aws_error
    def list_all_models_paginated(self, max_keys: int = 100):
        """List all models with pagination from acme-inc-2025-prod-financial-models"""
        all_objects = []
        continuation_token = None
        
        while True:
            list_kwargs = {
                'Bucket': self.models_bucket,
                'MaxKeys': max_keys
            }
            
            if continuation_token:
                list_kwargs['ContinuationToken'] = continuation_token
            
            response = self.s3_client.list_objects_v2(**list_kwargs)
            all_objects.extend(response.get('Contents', []))
            
            if not response.get('IsTruncated'):
                break
            
            continuation_token = response.get('NextContinuationToken')
        
        return all_objects
    
    @handle_aws_error
    def get_model_with_version(self, model_id: str, version_id: str):
        """Get specific version of model from acme-inc-2025-prod-financial-models"""
        key = f"models/{model_id}/config.json"
        
        response = self.s3_client.get_object(
            Bucket=self.models_bucket,
            Key=key,
            VersionId=version_id
        )
        
        return json.loads(response['Body'].read())
    
    @handle_aws_error
    def multipart_upload_large_model(self, model_id: str, model_data: Dict):
        """Upload large model using multipart upload to acme-inc-2025-prod-financial-models"""
        key = f"models/{model_id}/large_config.json"
        body = json.dumps(model_data, indent=2).encode('utf-8')
        
        # Initiate multipart upload
        response = self.s3_client.create_multipart_upload(
            Bucket=self.models_bucket,
            Key=key,
            ContentType='application/json'
        )
        
        upload_id = response['UploadId']
        
        # For demo purposes, just upload as single part
        part_response = self.s3_client.upload_part(
            Bucket=self.models_bucket,
            Key=key,
            PartNumber=1,
            UploadId=upload_id,
            Body=body
        )
        
        # Complete multipart upload
        complete_response = self.s3_client.complete_multipart_upload(
            Bucket=self.models_bucket,
            Key=key,
            UploadId=upload_id,
            MultipartUpload={
                'Parts': [
                    {'ETag': part_response['ETag'], 'PartNumber': 1}
                ]
            }
        )
        
        return complete_response
    
    @handle_aws_error
    def get_model_acl(self, model_id: str):
        """Get model ACL from acme-inc-2025-prod-financial-models"""
        key = f"models/{model_id}/config.json"
        
        response = self.s3_client.get_object_acl(
            Bucket=self.models_bucket,
            Key=key
        )
        return response
    
    @handle_aws_error
    def restore_archived_model(self, model_id: str):
        """Restore archived model from Glacier in acme-inc-2025-prod-financial-models"""
        key = f"models/{model_id}/config.json"
        
        response = self.s3_client.restore_object(
            Bucket=self.models_bucket,
            Key=key,
            RestoreRequest={
                'Days': 7,
                'GlacierJobParameters': {
                    'Tier': 'Standard'
                }
            }
        )
        return response
    
    @handle_aws_error
    def generate_presigned_url_for_model(self, model_id: str, expiration: int = 3600):
        """Generate presigned URL for model in acme-inc-2025-prod-financial-models"""
        key = f"models/{model_id}/config.json"
        
        url = self.s3_client.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': self.models_bucket,
                'Key': key
            },
            ExpiresIn=expiration
        )
        return url
    
    # ========== S3 Operations on acme-inc-2025-prod-employee-reports ==========
    
    @handle_aws_error
    def list_reports_by_prefix(self, prefix: str):
        """List reports by prefix from acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.list_objects_v2(
            Bucket=self.reports_bucket,
            Prefix=prefix
        )
        return response.get('Contents', [])
    
    @handle_aws_error
    def get_report_byte_range(self, report_key: str, start: int, end: int):
        """Get byte range of report from acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.get_object(
            Bucket=self.reports_bucket,
            Key=report_key,
            Range=f'bytes={start}-{end}'
        )
        return response['Body'].read()
    
    @handle_aws_error
    def put_report_with_metadata(self, report_key: str, data: Dict, metadata: Dict):
        """Upload report with custom metadata to acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.put_object(
            Bucket=self.reports_bucket,
            Key=report_key,
            Body=json.dumps(data, indent=2),
            ContentType='application/json',
            Metadata=metadata,
            ServerSideEncryption='AES256'
        )
        return response
    
    @handle_aws_error
    def copy_report_cross_bucket(self, source_key: str, dest_bucket: str, dest_key: str):
        """Copy report from acme-inc-2025-prod-employee-reports to another bucket"""
        copy_source = {
            'Bucket': self.reports_bucket,
            'Key': source_key
        }
        
        response = self.s3_client.copy_object(
            CopySource=copy_source,
            Bucket=dest_bucket,
            Key=dest_key
        )
        return response
    
    @handle_aws_error
    def generate_presigned_upload_url(self, report_key: str, expiration: int = 3600):
        """Generate presigned URL for uploading to acme-inc-2025-prod-employee-reports"""
        url = self.s3_client.generate_presigned_url(
            'put_object',
            Params={
                'Bucket': self.reports_bucket,
                'Key': report_key
            },
            ExpiresIn=expiration
        )
        return url
    
    @handle_aws_error
    def batch_delete_old_reports(self, days_old: int = 365):
        """Batch delete reports older than specified days from acme-inc-2025-prod-employee-reports"""
        cutoff_date = datetime.utcnow() - timedelta(days=days_old)
        
        # List all reports
        response = self.s3_client.list_objects_v2(
            Bucket=self.reports_bucket
        )
        
        objects_to_delete = []
        for obj in response.get('Contents', []):
            if obj['LastModified'].replace(tzinfo=None) < cutoff_date:
                objects_to_delete.append({'Key': obj['Key']})
        
        if objects_to_delete:
            delete_response = self.s3_client.delete_objects(
                Bucket=self.reports_bucket,
                Delete={'Objects': objects_to_delete}
            )
            return delete_response.get('Deleted', [])
        
        return []
    
    @handle_aws_error
    def get_report_lifecycle_config(self):
        """Get lifecycle configuration for acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.get_bucket_lifecycle_configuration(
            Bucket=self.reports_bucket
        )
        return response.get('Rules', [])
    
    @handle_aws_error
    def upload_report_with_storage_class(self, report_key: str, data: Dict, storage_class: str = 'STANDARD'):
        """Upload report with specific storage class to acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.put_object(
            Bucket=self.reports_bucket,
            Key=report_key,
            Body=json.dumps(data, indent=2),
            ContentType='application/json',
            StorageClass=storage_class  # STANDARD, INTELLIGENT_TIERING, GLACIER, etc.
        )
        return response
    
    # ========== Cross-Resource Operations ==========
    
    @handle_aws_error
    def sync_user_data_across_resources(self, user_id: str):
        """Sync user data across all 4 AWS resources"""
        # Get data from acme-inc-2025-prod-user-logs
        user_logs = self.user_logs_table.query(
            KeyConditionExpression=Key('user_id').eq(user_id)
        ).get('Items', [])
        
        # Get data from acme-inc-2025-prod-financial-model-results
        model_results = self.results_table.query(
            KeyConditionExpression=Key('user_id').eq(user_id)
        ).get('Items', [])
        
        # List user reports from acme-inc-2025-prod-employee-reports
        reports = self.s3_client.list_objects_v2(
            Bucket=self.reports_bucket,
            Prefix=f"reports/{user_id}/"
        ).get('Contents', [])
        
        # List user-specific models from acme-inc-2025-prod-financial-models
        models = self.s3_client.list_objects_v2(
            Bucket=self.models_bucket,
            Prefix=f"models/user_{user_id}/"
        ).get('Contents', [])
        
        return {
            'user_id': user_id,
            'logs_count': len(user_logs),
            'results_count': len(model_results),
            'reports_count': len(reports),
            'models_count': len(models)
        }

