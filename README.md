# ACME Inc Stock Trading Backend

A Python-based stock trading backend system that integrates with AWS services for data storage and analytics.

## Architecture

This system uses the following AWS resources:

### DynamoDB Tables
- `acme-inc-2025-prod-user-logs` - Stores user activity and trading logs
- `acme-inc-2025-prod-financial-model-results` - Stores financial model calculation results

### S3 Buckets
- `acme-inc-2025-prod-financial-models` - Stores financial model definitions and configurations
- `acme-inc-2025-prod-employee-reports` - Stores generated employee performance reports

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure AWS credentials:
```bash
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=us-east-1
```

3. Run the application:
```bash
python app.py
```

## Project Structure

- `app.py` - Main Flask application
- `config/` - Configuration files
- `models/` - Data models
- `services/` - Business logic layer
- `utils/` - Utility functions
- `api/` - API endpoints

