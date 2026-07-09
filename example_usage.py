"""
Example Usage Script
Demonstrates how to use the stock trading backend with AWS resources
"""

from datetime import datetime
from models.trade import Trade
from services.trading_service import TradingService
from services.financial_model_service import FinancialModelService
from services.reporting_service import ReportingService
from services.analytics_service import AnalyticsService
import uuid

# Trade Execution Example
def example_trade_execution():
    """
    Example: Execute a trade
    - Logs to acme-inc-2025-prod-user-logs
    - Uses models from acme-inc-2025-prod-financial-models
    """
    print("\n=== Trade Execution Example ===")
    
    trading_service = TradingService()
    
    trade = Trade(
        trade_id=str(uuid.uuid4()),
        user_id="user-12345",
        symbol="AAPL",
        quantity=100,
        price=175.50,
        trade_type="BUY"
    )
    
    result = trading_service.execute_trade(trade)
    print(f"Trade executed: {result['trade']['trade_id']}")
    print(f"Status: {result['trade']['status']}")
    print(f"Logged to: {result['logged_to']}")

# Financial Model Execution Example
def example_model_execution():
    """
    Example: Run a financial model
    - Reads from acme-inc-2025-prod-financial-models
    - Stores results in acme-inc-2025-prod-financial-model-results
    """
    print("\n=== Financial Model Execution Example ===")
    
    model_service = FinancialModelService()
    
    inputs = {
        'symbol': 'GOOGL',
        'timeframe': '1Y',
        'risk_tolerance': 0.5
    }
    
    result = model_service.run_financial_model(
        user_id="user-12345",
        model_id="momentum_analyzer_v2",
        inputs=inputs
    )
    
    print(f"Model executed: {result.model_id}")
    print(f"Confidence: {result.confidence_score}")
    print(f"Recommendations: {result.recommendations}")
    print("Stored in: acme-inc-2025-prod-financial-model-results")

# Report Generation Example
def example_report_generation():
    """
    Example: Generate an employee performance report
    - Reads from acme-inc-2025-prod-user-logs
    - Reads from acme-inc-2025-prod-financial-model-results
    - Stores in acme-inc-2025-prod-employee-reports
    """
    print("\n=== Report Generation Example ===")
    
    reporting_service = ReportingService()
    
    result = reporting_service.generate_employee_performance_report(
        user_id="user-12345",
        period="monthly"
    )
    
    print(f"Report generated successfully")
    print(f"Location: {result['report_location']}")
    print(f"Total trades: {result['report_data']['total_trades']}")
    print(f"Total model runs: {result['report_data']['total_model_runs']}")

# Platform Analytics Example
def example_analytics():
    """
    Example: Get platform analytics
    - Analyzes all 4 AWS resources:
      * acme-inc-2025-prod-user-logs
      * acme-inc-2025-prod-financial-model-results
      * acme-inc-2025-prod-financial-models
      * acme-inc-2025-prod-employee-reports
    """
    print("\n=== Platform Analytics Example ===")
    
    analytics_service = AnalyticsService()
    
    analytics = analytics_service.get_platform_analytics()
    
    print(f"User activity source: {analytics['user_activity']['source']}")
    print(f"Model performance source: {analytics['model_performance']['source']}")
    print(f"Total events: {analytics['user_activity']['total_events']}")
    print(f"Total model runs: {analytics['model_performance']['total_model_runs']}")
    
    # Show S3 storage metrics
    models_bucket = analytics['storage_metrics']['financial_models_bucket']
    reports_bucket = analytics['storage_metrics']['employee_reports_bucket']
    print(f"\nFinancial models bucket: {models_bucket['name']}")
    print(f"Employee reports bucket: {reports_bucket['name']}")


def example_comprehensive_user_analytics():
    """
    Example: Get comprehensive analytics for a user
    Uses all 4 AWS resources
    """
    print("\n=== Comprehensive User Analytics Example ===")
    
    analytics_service = AnalyticsService()
    
    user_analytics = analytics_service.get_user_comprehensive_analytics("user-12345")
    
    print(f"User ID: {user_analytics['user_id']}")
    print(f"Activity data from: {user_analytics['activity_from_logs']['source']}")
    print(f"Model results from: {user_analytics['model_results_summary']['source']}")
    print(f"Reports from: {user_analytics['reports_generated']['source']}")
    print(f"Accessed models from: {user_analytics['accessed_models']['source']}")


if __name__ == "__main__":
    print("=" * 60)
    print("ACME Inc Stock Trading Backend - Usage Examples")
    print("=" * 60)
    print("\nThis script demonstrates interactions with all AWS resources:")
    print("  - acme-inc-2025-prod-user-logs (DynamoDB)")
    print("  - acme-inc-2025-prod-financial-model-results (DynamoDB)")
    print("  - acme-inc-2025-prod-financial-models (S3)")
    print("  - acme-inc-2025-prod-employee-reports (S3)")
    print("\nNote: AWS credentials must be configured for this to work.")
    print("=" * 60)
    
    # Run examples (commented out as they require AWS credentials)
    # Uncomment these to run with proper AWS configuration
    
    # example_trade_execution()
    # example_model_execution()
    # example_report_generation()
    # example_analytics()
    # example_comprehensive_user_analytics()
    
    print("\n✓ Example script loaded successfully!")
    print("Uncomment the function calls in __main__ to run examples.")

