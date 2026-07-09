# Boto3 Operations Reference

This document lists ALL boto3 operations used throughout the codebase, organized by AWS resource.

## DynamoDB Operations on `acme-inc-2025-prod-user-logs`

### Table Operations (using DynamoDB Resource)
1. **put_item** - Write log entries
   - `utils/logger.py::log_trade_execution()`
   - `utils/logger.py::log_model_access()`
   - `utils/logger.py::log_report_generation()`

2. **get_item** - Retrieve specific log entry by key
   - `utils/logger.py::get_specific_log()`
   - `services/data_management_service.py::get_item_with_projection()`

3. **query** - Query logs by user_id
   - `utils/logger.py::get_user_logs()`
   - `services/reporting_service.py::_fetch_user_activity()`
   - `services/data_management_service.py::query_logs_with_filter()`
   - `services/data_management_service.py::delete_old_logs()`

4. **update_item** - Update existing log entries
   - `utils/logger.py::update_log_entry()`
   - `services/reporting_service.py::update_user_log()`

5. **delete_item** - Delete specific log entries
   - `utils/logger.py::delete_log_entry()`
   - `services/data_management_service.py::delete_old_logs()`

6. **scan** - Full table scan with filters
   - `utils/logger.py::scan_logs_by_action()`
   - `services/reporting_service.py::scan_all_user_activities()`
   - `services/data_management_service.py::scan_logs_with_pagination()`

7. **batch_get_item** - Batch retrieve multiple items
   - `utils/logger.py::batch_get_logs()`
   - `services/data_management_service.py::batch_get_user_logs()`

8. **batch_writer** - Batch write operations
   - `services/data_management_service.py::batch_write_user_logs()`

---

## DynamoDB Operations on `acme-inc-2025-prod-financial-model-results`

### Table Operations (using DynamoDB Resource)
1. **put_item** - Store model results
   - `services/financial_model_service.py::_store_result()`

2. **get_item** - Retrieve specific model result
   - `services/financial_model_service.py::get_model_result_by_id()`

3. **query** - Query results by user_id
   - `services/financial_model_service.py::get_model_results()`
   - `services/reporting_service.py::_fetch_user_model_results()`
   - `services/data_management_service.py::query_results_with_pagination()`

4. **update_item** - Update model results
   - `services/financial_model_service.py::update_model_result()`
   - `services/data_management_service.py::conditional_update_result()` (with conditional expression)
   - `services/data_management_service.py::atomic_counter_increment()` (atomic ADD operation)

5. **delete_item** - Delete model results
   - `services/financial_model_service.py::delete_model_result()`

6. **scan** - Scan for results by confidence
   - `services/financial_model_service.py::scan_low_confidence_results()`
   - `services/data_management_service.py::scan_results_by_confidence()`

7. **batch_get_item** - Batch retrieve results
   - `services/data_management_service.py::batch_get_model_results()`

8. **batch_writer** - Batch write results
   - `services/financial_model_service.py::batch_write_model_results()`

---

## S3 Operations on `acme-inc-2025-prod-financial-models`

### Object Operations (using S3 Client)
1. **get_object** - Retrieve model configurations
   - `services/financial_model_service.py::_fetch_model_from_s3()`
   - `services/data_management_service.py::get_model_with_version()` (with VersionId)

2. **put_object** - Upload model configurations
   - `services/financial_model_service.py::upload_model_to_s3()`

3. **delete_object** - Delete models
   - `services/financial_model_service.py::delete_model_from_s3()`

4. **copy_object** - Copy models within bucket
   - `services/financial_model_service.py::copy_model_in_s3()`

5. **list_objects_v2** - List models by prefix
   - `services/financial_model_service.py::get_models_for_symbol()`
   - `services/data_management_service.py::list_all_models_paginated()` (with pagination)

6. **head_object** - Get object metadata
   - `services/financial_model_service.py::get_model_metadata()`

7. **put_object_tagging** - Add tags to models
   - `services/financial_model_service.py::tag_model_in_s3()`

8. **get_object_tagging** - Retrieve object tags
   - `services/financial_model_service.py::get_model_tags()`

9. **create_multipart_upload** - Initiate multipart upload
   - `services/data_management_service.py::multipart_upload_large_model()`

10. **upload_part** - Upload part in multipart upload
    - `services/data_management_service.py::multipart_upload_large_model()`

11. **complete_multipart_upload** - Complete multipart upload
    - `services/data_management_service.py::multipart_upload_large_model()`

12. **get_object_acl** - Get object access control list
    - `services/data_management_service.py::get_model_acl()`

13. **restore_object** - Restore from Glacier
    - `services/data_management_service.py::restore_archived_model()`

14. **generate_presigned_url** - Generate temporary access URL
    - `services/data_management_service.py::generate_presigned_url_for_model()`

---

## S3 Operations on `acme-inc-2025-prod-employee-reports`

### Object Operations (using S3 Client)
1. **put_object** - Upload reports
   - `services/reporting_service.py::_upload_report_to_s3()`
   - `services/data_management_service.py::put_report_with_metadata()` (with metadata)
   - `services/data_management_service.py::upload_report_with_storage_class()` (with storage class)

2. **get_object** - Retrieve reports
   - `services/reporting_service.py::get_report_by_key()`
   - `services/data_management_service.py::get_report_byte_range()` (with Range header)

3. **delete_object** - Delete single report
   - `services/reporting_service.py::delete_report()`

4. **delete_objects** - Batch delete reports
   - `services/reporting_service.py::batch_delete_reports()`
   - `services/data_management_service.py::batch_delete_old_reports()`

5. **copy_object** - Copy reports
   - `services/reporting_service.py::copy_report()`
   - `services/reporting_service.py::archive_old_reports()`
   - `services/data_management_service.py::copy_report_cross_bucket()`

6. **list_objects_v2** - List reports
   - `services/reporting_service.py::list_user_reports()`
   - `services/data_management_service.py::list_reports_by_prefix()`
   - `services/data_management_service.py::batch_delete_old_reports()`

7. **head_object** - Get report metadata
   - `services/reporting_service.py::get_report_metadata()`

8. **put_object_tagging** - Tag reports
   - `services/reporting_service.py::tag_report()`

9. **get_bucket_lifecycle_configuration** - Get lifecycle rules
   - `services/data_management_service.py::get_report_lifecycle_config()`

10. **generate_presigned_url** - Generate upload/download URLs
    - `services/data_management_service.py::generate_presigned_upload_url()`

---

## Summary Statistics

### DynamoDB Operations (Both Tables Combined)
- **Total Operations**: 8 unique operation types
  - `put_item` (write)
  - `get_item` (read single)
  - `query` (read multiple with key)
  - `update_item` (modify)
  - `delete_item` (remove)
  - `scan` (read all with filter)
  - `batch_get_item` (batch read)
  - `batch_writer` (batch write)

### S3 Operations (Both Buckets Combined)
- **Total Operations**: 14+ unique operation types
  - `get_object` (download)
  - `put_object` (upload)
  - `delete_object` (delete single)
  - `delete_objects` (delete batch)
  - `copy_object` (copy)
  - `list_objects_v2` (list)
  - `head_object` (metadata)
  - `put_object_tagging` (tag)
  - `get_object_tagging` (get tags)
  - `get_object_acl` (ACL)
  - `restore_object` (Glacier restore)
  - `generate_presigned_url` (temporary URLs)
  - `create_multipart_upload` (large files)
  - `upload_part` (multipart)
  - `complete_multipart_upload` (multipart)
  - `get_bucket_lifecycle_configuration` (lifecycle)

### Files with Boto3 Calls
1. `utils/logger.py` - 7 methods with DynamoDB operations
2. `services/financial_model_service.py` - 15+ methods with DynamoDB and S3 operations
3. `services/reporting_service.py` - 11+ methods with DynamoDB and S3 operations
4. `services/data_management_service.py` - 25+ methods with advanced DynamoDB and S3 operations
5. `services/analytics_service.py` - Uses all resources for analytics

### API Endpoints Exposing Boto3 Operations
- `/api/trades/*` - 4 endpoints
- `/api/models/*` - 4 endpoints
- `/api/reports/*` - 3 endpoints
- `/api/analytics/*` - 2 endpoints
- `/api/data/*` - 12 endpoints (NEW - advanced operations)

**Total: 25+ API endpoints** using boto3 operations across all 4 AWS resources!

