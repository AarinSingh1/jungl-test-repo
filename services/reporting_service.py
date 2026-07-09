"""Reporting Service - Generates and stores employee reports"""
import json
from datetime import datetime
from typing import Dict, List
from utils.aws_clients import AWSClientManager, handle_aws_error
from utils.logger import UserActivityLogger
from config.aws_config import S3_BUCKETS, DYNAMODB_TABLES


class ReportingService:
    """Service for generating and managing employee reports"""
    
    def __init__(self):
        self.s3_client = AWSClientManager.get_s3_client()
        self.dynamodb = AWSClientManager.get_dynamodb_resource()
        self.logger = UserActivityLogger()
        self.reports_bucket = S3_BUCKETS['employee_reports']
        self.user_logs_table = self.dynamodb.Table(DYNAMODB_TABLES['user_logs'])
        self.results_table = self.dynamodb.Table(DYNAMODB_TABLES['financial_results'])
    
    @handle_aws_error
    def generate_employee_performance_report(self, user_id: str, period: str) -> Dict:
        """
        Generate employee performance report and store in acme-inc-2025-prod-employee-reports
        """
        # Fetch user activity from acme-inc-2025-prod-user-logs
        user_logs = self._fetch_user_activity(user_id)
        
        # Fetch financial model results from acme-inc-2025-prod-financial-model-results
        model_results = self._fetch_user_model_results(user_id)
        
        # Generate report data
        report_data = {
            'user_id': user_id,
            'period': period,
            'generated_at': datetime.utcnow().isoformat(),
            'total_trades': len([log for log in user_logs if log.get('action') == 'TRADE_EXECUTION']),
            'total_model_runs': len(model_results),
            'performance_metrics': {
                'accuracy': 0.89,
                'profit_loss': 15000.00,
                'models_accessed': len(model_results)
            },
            'activity_summary': self._summarize_activity(user_logs)
        }
        
        # Upload report to S3 bucket acme-inc-2025-prod-employee-reports
        report_key = self._upload_report_to_s3(user_id, period, report_data)
        
        # Log report generation to acme-inc-2025-prod-user-logs
        self.logger.log_report_generation(user_id, 'PERFORMANCE_REPORT')
        
        return {
            'success': True,
            'report_location': f"s3://{self.reports_bucket}/{report_key}",
            'report_data': report_data
        }
    
    @handle_aws_error
    def generate_team_summary_report(self, team_ids: List[str]) -> Dict:
        """
        Generate team summary report using data from multiple AWS resources
        """
        team_data = []
        
        for user_id in team_ids:
            # Pull data from acme-inc-2025-prod-user-logs
            user_activity = self._fetch_user_activity(user_id)
            
            # Pull results from acme-inc-2025-prod-financial-model-results
            model_performance = self._fetch_user_model_results(user_id)
            
            team_data.append({
                'user_id': user_id,
                'activities': len(user_activity),
                'model_results': len(model_performance)
            })
        
        report_data = {
            'team_ids': team_ids,
            'generated_at': datetime.utcnow().isoformat(),
            'team_summary': team_data,
            'aggregate_metrics': self._calculate_team_metrics(team_data)
        }
        
        # Store in acme-inc-2025-prod-employee-reports
        report_key = self._upload_report_to_s3('TEAM', 'summary', report_data)
        
        return {
            'success': True,
            'report_location': f"s3://{self.reports_bucket}/{report_key}"
        }
    
    @handle_aws_error
    def _fetch_user_activity(self, user_id: str) -> List[Dict]:
        """Fetch user activity from acme-inc-2025-prod-user-logs"""
        response = self.user_logs_table.query(
            KeyConditionExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        return response.get('Items', [])
    
    @handle_aws_error
    def _fetch_user_model_results(self, user_id: str) -> List[Dict]:
        """Fetch user's model results from acme-inc-2025-prod-financial-model-results"""
        response = self.results_table.query(
            KeyConditionExpression='user_id = :uid',
            ExpressionAttributeValues={':uid': user_id}
        )
        return response.get('Items', [])
    
    @handle_aws_error
    def _upload_report_to_s3(self, user_id: str, period: str, report_data: Dict) -> str:
        """Upload report to acme-inc-2025-prod-employee-reports S3 bucket"""
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        key = f"reports/{user_id}/{period}_{timestamp}.json"
        
        self.s3_client.put_object(
            Bucket=self.reports_bucket,
            Key=key,
            Body=json.dumps(report_data, indent=2),
            ContentType='application/json',
            Metadata={
                'user_id': user_id,
                'period': period,
                'generated_at': timestamp
            }
        )
        
        return key
    
    @handle_aws_error
    def list_user_reports(self, user_id: str) -> List[Dict]:
        """List all reports for a user from acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.list_objects_v2(
            Bucket=self.reports_bucket,
            Prefix=f"reports/{user_id}/"
        )
        
        reports = []
        for obj in response.get('Contents', []):
            reports.append({
                'key': obj['Key'],
                'last_modified': obj['LastModified'],
                'size': obj['Size']
            })
        
        return reports
    
    def _summarize_activity(self, logs: List[Dict]) -> Dict:
        """Summarize user activity"""
        return {
            'total_actions': len(logs),
            'trades': len([l for l in logs if l.get('action') == 'TRADE_EXECUTION']),
            'model_accesses': len([l for l in logs if l.get('action') == 'MODEL_ACCESS']),
            'reports_generated': len([l for l in logs if l.get('action') == 'REPORT_GENERATION'])
        }
    
    def _calculate_team_metrics(self, team_data: List[Dict]) -> Dict:
        """Calculate aggregate team metrics"""
        return {
            'total_team_members': len(team_data),
            'total_activities': sum(d['activities'] for d in team_data),
            'total_model_results': sum(d['model_results'] for d in team_data)
        }
    
    @handle_aws_error
    def get_report_by_key(self, report_key: str) -> Dict:
        """Get specific report using get_object from acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.get_object(
            Bucket=self.reports_bucket,
            Key=report_key
        )
        
        report_data = json.loads(response['Body'].read())
        return report_data
    
    @handle_aws_error
    def delete_report(self, report_key: str):
        """Delete report using delete_object from acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.delete_object(
            Bucket=self.reports_bucket,
            Key=report_key
        )
        return response
    
    @handle_aws_error
    def copy_report(self, source_key: str, dest_key: str):
        """Copy report within acme-inc-2025-prod-employee-reports bucket"""
        copy_source = {
            'Bucket': self.reports_bucket,
            'Key': source_key
        }
        
        response = self.s3_client.copy_object(
            CopySource=copy_source,
            Bucket=self.reports_bucket,
            Key=dest_key
        )
        return response
    
    @handle_aws_error
    def get_report_metadata(self, report_key: str):
        """Get report metadata using head_object from acme-inc-2025-prod-employee-reports"""
        response = self.s3_client.head_object(
            Bucket=self.reports_bucket,
            Key=report_key
        )
        
        return {
            'size': response['ContentLength'],
            'last_modified': response['LastModified'],
            'metadata': response.get('Metadata', {}),
            'content_type': response.get('ContentType')
        }
    
    @handle_aws_error
    def archive_old_reports(self, user_id: str, days_old: int = 90):
        """Archive old reports by copying to archive folder in acme-inc-2025-prod-employee-reports"""
        reports = self.list_user_reports(user_id)
        archived_count = 0
        
        for report in reports:
            # Check if report is old enough
            age = (datetime.utcnow() - report['last_modified'].replace(tzinfo=None)).days
            if age > days_old:
                source_key = report['key']
                archive_key = f"archive/{source_key}"
                
                # Copy to archive
                self.copy_report(source_key, archive_key)
                archived_count += 1
        
        return {'archived': archived_count}
    
    @handle_aws_error
    def batch_delete_reports(self, report_keys: List[str]):
        """Batch delete multiple reports from acme-inc-2025-prod-employee-reports"""
        delete_objects = [{'Key': key} for key in report_keys]
        
        response = self.s3_client.delete_objects(
            Bucket=self.reports_bucket,
            Delete={'Objects': delete_objects}
        )
        
        return response.get('Deleted', [])
    
    @handle_aws_error
    def tag_report(self, report_key: str, tags: Dict[str, str]):
        """Add tags to report in acme-inc-2025-prod-employee-reports"""
        tag_set = [{'Key': k, 'Value': v} for k, v in tags.items()]
        
        response = self.s3_client.put_object_tagging(
            Bucket=self.reports_bucket,
            Key=report_key,
            Tagging={'TagSet': tag_set}
        )
        return response
    
    @handle_aws_error
    def scan_all_user_activities(self):
        """Scan all user activities from acme-inc-2025-prod-user-logs"""
        response = self.user_logs_table.scan()
        return response.get('Items', [])
    
    @handle_aws_error
    def update_user_log(self, user_id: str, timestamp: str, updates: Dict):
        """Update user log entry in acme-inc-2025-prod-user-logs"""
        update_expr = "SET " + ", ".join([f"{k} = :{k}" for k in updates.keys()])
        expr_values = {f":{k}": v for k, v in updates.items()}
        
        response = self.user_logs_table.update_item(
            Key={'user_id': user_id, 'timestamp': timestamp},
            UpdateExpression=update_expr,
            ExpressionAttributeValues=expr_values,
            ReturnValues='ALL_NEW'
        )
        return response.get('Attributes')

