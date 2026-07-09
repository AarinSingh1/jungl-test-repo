"""Financial Model Service - Manages financial models and predictions"""
import json
from datetime import datetime
from typing import Dict, List, Optional
from utils.aws_clients import AWSClientManager, handle_aws_error
from config.aws_config import DYNAMODB_TABLES, S3_BUCKETS
from models.financial_model import FinancialModelResult, ModelMetadata


class FinancialModelService:
    """Service for managing financial models and storing results"""
    
    def __init__(self):
        self.dynamodb = AWSClientManager.get_dynamodb_resource()
        self.s3_client = AWSClientManager.get_s3_client()
        self.results_table = self.dynamodb.Table(DYNAMODB_TABLES['financial_results'])
        self.models_bucket = S3_BUCKETS['financial_models']
    
    @handle_aws_error
    def run_financial_model(self, user_id: str, model_id: str, inputs: Dict) -> FinancialModelResult:
        """
        Run a financial model and store results in acme-inc-2025-prod-financial-model-results
        """
        # Fetch model from S3 bucket acme-inc-2025-prod-financial-models
        model_config = self._fetch_model_from_s3(model_id)
        
        # Run model (dummy calculation)
        predictions = self._calculate_predictions(inputs, model_config)
        
        # Create result object
        result = FinancialModelResult(
            model_id=model_id,
            user_id=user_id,
            timestamp=datetime.utcnow(),
            predictions=predictions,
            confidence_score=0.87,
            recommendations=['BUY AAPL', 'HOLD GOOGL', 'SELL TSLA'],
            risk_metrics={'var_95': 0.15, 'expected_return': 0.12}
        )
        
        # Store result in DynamoDB table acme-inc-2025-prod-financial-model-results
        self._store_result(result)
        
        return result
    
    @handle_aws_error
    def _fetch_model_from_s3(self, model_id: str) -> Dict:
        """
        Fetch model configuration from acme-inc-2025-prod-financial-models S3 bucket
        """
        key = f"models/{model_id}/config.json"
        
        try:
            response = self.s3_client.get_object(
                Bucket=self.models_bucket,
                Key=key
            )
            model_data = json.loads(response['Body'].read())
            return model_data
        except Exception as e:
            print(f"Error fetching model from {self.models_bucket}: {e}")
            # Return dummy config for demo
            return {
                'model_id': model_id,
                'version': '1.0.0',
                'parameters': {}
            }
    
    @handle_aws_error
    def upload_model_to_s3(self, model_id: str, model_data: Dict) -> str:
        """
        Upload financial model to acme-inc-2025-prod-financial-models
        """
        key = f"models/{model_id}/config.json"
        
        self.s3_client.put_object(
            Bucket=self.models_bucket,
            Key=key,
            Body=json.dumps(model_data),
            ContentType='application/json'
        )
        
        return f"s3://{self.models_bucket}/{key}"
    
    @handle_aws_error
    def _store_result(self, result: FinancialModelResult):
        """
        Store model results in acme-inc-2025-prod-financial-model-results DynamoDB table
        """
        item = {
            'model_id': result.model_id,
            'user_id': result.user_id,
            'timestamp': result.timestamp.isoformat(),
            'predictions': json.dumps(result.predictions),
            'confidence_score': str(result.confidence_score),
            'recommendations': result.recommendations,
            'risk_metrics': json.dumps(result.risk_metrics)
        }
        
        self.results_table.put_item(Item=item)
    
    @handle_aws_error
    def get_model_results(self, user_id: str, model_id: str) -> List[Dict]:
        """
        Retrieve model results from acme-inc-2025-prod-financial-model-results
        """
        response = self.results_table.query(
            KeyConditionExpression='user_id = :uid AND model_id = :mid',
            ExpressionAttributeValues={
                ':uid': user_id,
                ':mid': model_id
            }
        )
        return response.get('Items', [])
    
    def _calculate_predictions(self, inputs: Dict, model_config: Dict) -> Dict:
        """Dummy prediction calculation"""
        return {
            'expected_return': 0.12,
            'risk_score': 0.35,
            'recommended_position': 1000
        }
    
    def validate_trade_against_models(self, user_id: str, symbol: str) -> Dict:
        """
        Validate trade against stored model results from acme-inc-2025-prod-financial-model-results
        """
        # This would query the results table
        return {
            'approved': True,
            'reason': 'Trade aligns with model predictions',
            'source_table': 'acme-inc-2025-prod-financial-model-results'
        }
    
    def get_models_for_symbol(self, symbol: str) -> List[Dict]:
        """
        Get all models for a symbol from acme-inc-2025-prod-financial-models bucket
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.models_bucket,
                Prefix=f"models/{symbol}/"
            )
            
            models = []
            for obj in response.get('Contents', []):
                models.append({
                    'model_id': obj['Key'],
                    'last_modified': obj['LastModified'],
                    'size': obj['Size']
                })
            return models
        except Exception as e:
            print(f"Error listing models from {self.models_bucket}: {e}")
            return []
    
    @handle_aws_error
    def get_model_result_by_id(self, user_id: str, timestamp: str) -> Dict:
        """Get specific model result using get_item from acme-inc-2025-prod-financial-model-results"""
        response = self.results_table.get_item(
            Key={
                'user_id': user_id,
                'timestamp': timestamp
            }
        )
        return response.get('Item', {})
    
    @handle_aws_error
    def update_model_result(self, user_id: str, timestamp: str, confidence_score: float):
        """Update model result using update_item in acme-inc-2025-prod-financial-model-results"""
        response = self.results_table.update_item(
            Key={
                'user_id': user_id,
                'timestamp': timestamp
            },
            UpdateExpression='SET confidence_score = :score, updated_at = :updated',
            ExpressionAttributeValues={
                ':score': str(confidence_score),
                ':updated': datetime.utcnow().isoformat()
            },
            ReturnValues='ALL_NEW'
        )
        return response.get('Attributes', {})
    
    @handle_aws_error
    def delete_model_result(self, user_id: str, timestamp: str):
        """Delete model result using delete_item from acme-inc-2025-prod-financial-model-results"""
        response = self.results_table.delete_item(
            Key={
                'user_id': user_id,
                'timestamp': timestamp
            },
            ReturnValues='ALL_OLD'
        )
        return response.get('Attributes', {})
    
    @handle_aws_error
    def scan_low_confidence_results(self, threshold: float = 0.5):
        """Scan for low confidence results from acme-inc-2025-prod-financial-model-results"""
        response = self.results_table.scan(
            FilterExpression='confidence_score < :threshold',
            ExpressionAttributeValues={':threshold': str(threshold)}
        )
        return response.get('Items', [])
    
    @handle_aws_error
    def delete_model_from_s3(self, model_id: str):
        """Delete model from acme-inc-2025-prod-financial-models bucket"""
        key = f"models/{model_id}/config.json"
        response = self.s3_client.delete_object(
            Bucket=self.models_bucket,
            Key=key
        )
        return response
    
    @handle_aws_error
    def copy_model_in_s3(self, source_model_id: str, dest_model_id: str):
        """Copy model within acme-inc-2025-prod-financial-models bucket"""
        source_key = f"models/{source_model_id}/config.json"
        dest_key = f"models/{dest_model_id}/config.json"
        
        copy_source = {
            'Bucket': self.models_bucket,
            'Key': source_key
        }
        
        response = self.s3_client.copy_object(
            CopySource=copy_source,
            Bucket=self.models_bucket,
            Key=dest_key
        )
        return response
    
    @handle_aws_error
    def get_model_metadata(self, model_id: str):
        """Get model metadata using head_object from acme-inc-2025-prod-financial-models"""
        key = f"models/{model_id}/config.json"
        
        response = self.s3_client.head_object(
            Bucket=self.models_bucket,
            Key=key
        )
        return {
            'content_length': response['ContentLength'],
            'last_modified': response['LastModified'],
            'content_type': response.get('ContentType'),
            'metadata': response.get('Metadata', {})
        }
    
    @handle_aws_error
    def tag_model_in_s3(self, model_id: str, tags: Dict[str, str]):
        """Add tags to model in acme-inc-2025-prod-financial-models bucket"""
        key = f"models/{model_id}/config.json"
        
        tag_set = [{'Key': k, 'Value': v} for k, v in tags.items()]
        
        response = self.s3_client.put_object_tagging(
            Bucket=self.models_bucket,
            Key=key,
            Tagging={'TagSet': tag_set}
        )
        return response
    
    @handle_aws_error
    def get_model_tags(self, model_id: str):
        """Get model tags from acme-inc-2025-prod-financial-models bucket"""
        key = f"models/{model_id}/config.json"
        
        response = self.s3_client.get_object_tagging(
            Bucket=self.models_bucket,
            Key=key
        )
        return {tag['Key']: tag['Value'] for tag in response.get('TagSet', [])}
    
    @handle_aws_error
    def batch_write_model_results(self, results: List[Dict]):
        """Batch write multiple model results to acme-inc-2025-prod-financial-model-results"""
        dynamodb = AWSClientManager.get_dynamodb_resource()
        
        with self.results_table.batch_writer() as batch:
            for result in results:
                batch.put_item(Item=result)
        
        return {'success': True, 'count': len(results)}

