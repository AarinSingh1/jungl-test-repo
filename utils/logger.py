"""Logging Utility"""
import json
from datetime import datetime
from typing import Dict, Any
from utils.aws_clients import AWSClientManager, handle_aws_error
from config.aws_config import DYNAMODB_TABLES


class UserActivityLogger:
    """Logs user activity to DynamoDB"""
    
    def __init__(self):
        self.dynamodb = AWSClientManager.get_dynamodb_resource()
        self.table_name = DYNAMODB_TABLES['user_logs']
        self.table = self.dynamodb.Table(self.table_name)
    
    @handle_aws_error
    def log_trade_execution(self, user_id: str, trade_data: Dict[str, Any]):
        """Log a trade execution"""
        log_entry = {
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat(),
            'action': 'TRADE_EXECUTION',
            'trade_data': json.dumps(trade_data),
            'symbol': trade_data.get('symbol', 'UNKNOWN'),
            'quantity': trade_data.get('quantity', 0),
            'price': str(trade_data.get('price', 0))
        }
        
        response = self.table.put_item(Item=log_entry)
        return response
    
    @handle_aws_error
    def log_model_access(self, user_id: str, model_id: str):
        """Log access to a financial model"""
        log_entry = {
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat(),
            'action': 'MODEL_ACCESS',
            'model_id': model_id,
            'resource': 'acme-inc-2025-prod-financial-models'
        }
        
        response = self.table.put_item(Item=log_entry)
        return response
    
    @handle_aws_error
    def log_report_generation(self, user_id: str, report_type: str):
        """Log report generation"""
        log_entry = {
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat(),
            'action': 'REPORT_GENERATION',
            'report_type': report_type,
            'bucket': 'acme-inc-2025-prod-employee-reports'
        }
        
        response = self.table.put_item(Item=log_entry)
        return response
    
    @handle_aws_error
    def get_user_logs(self, user_id: str, limit: int = 100):
        """Retrieve user logs from acme-inc-2025-prod-user-logs"""
        response = self.table.query(
            KeyConditionExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id},
            Limit=limit,
            ScanIndexForward=False
        )
        return response.get('Items', [])
    
    @handle_aws_error
    def get_specific_log(self, user_id: str, timestamp: str):
        """Get a specific log entry using get_item from acme-inc-2025-prod-user-logs"""
        response = self.table.get_item(
            Key={
                'user_id': user_id,
                'timestamp': timestamp
            }
        )
        return response.get('Item')
    
    @handle_aws_error
    def update_log_entry(self, user_id: str, timestamp: str, updates: Dict[str, Any]):
        """Update a log entry using update_item in acme-inc-2025-prod-user-logs"""
        update_expression = "SET "
        expression_values = {}
        
        for i, (key, value) in enumerate(updates.items()):
            update_expression += f"{key} = :val{i}, "
            expression_values[f':val{i}'] = value
        
        update_expression = update_expression.rstrip(', ')
        
        response = self.table.update_item(
            Key={
                'user_id': user_id,
                'timestamp': timestamp
            },
            UpdateExpression=update_expression,
            ExpressionAttributeValues=expression_values,
            ReturnValues='ALL_NEW'
        )
        return response.get('Attributes')
    
    @handle_aws_error
    def delete_log_entry(self, user_id: str, timestamp: str):
        """Delete a log entry using delete_item from acme-inc-2025-prod-user-logs"""
        response = self.table.delete_item(
            Key={
                'user_id': user_id,
                'timestamp': timestamp
            },
            ReturnValues='ALL_OLD'
        )
        return response.get('Attributes')
    
    @handle_aws_error
    def scan_logs_by_action(self, action_type: str):
        """Scan all logs for a specific action type from acme-inc-2025-prod-user-logs"""
        response = self.table.scan(
            FilterExpression='#action = :action_val',
            ExpressionAttributeNames={'#action': 'action'},
            ExpressionAttributeValues={':action_val': action_type}
        )
        return response.get('Items', [])
    
    @handle_aws_error
    def batch_get_logs(self, log_keys: List[Dict[str, str]]):
        """Batch get multiple log entries from acme-inc-2025-prod-user-logs"""
        dynamodb = AWSClientManager.get_dynamodb_resource()
        
        response = dynamodb.batch_get_item(
            RequestItems={
                self.table_name: {
                    'Keys': log_keys
                }
            }
        )
        return response.get('Responses', {}).get(self.table_name, [])

