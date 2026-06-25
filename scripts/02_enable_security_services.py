import boto3
import json
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def enable_security_services():
    try:
        sts = boto3.client('sts')
        account_id = sts.get_caller_identity()['Account']
        bucket_name = f'aegis-security-datalake-{account_id}'
        region = 'us-east-1'
        
        # 1. Update S3 Bucket Policy to allow CloudTrail and Config to write
        logger.info("Updating S3 bucket policy for CloudTrail and Config access...")
        s3 = boto3.client('s3', region_name=region)
        
        policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Sid": "AWSCloudTrailAclCheck20150319",
                    "Effect": "Allow",
                    "Principal": {"Service": "cloudtrail.amazonaws.com"},
                    "Action": "s3:GetBucketAcl",
                    "Resource": f"arn:aws:s3:::{bucket_name}"
                },
                {
                    "Sid": "AWSCloudTrailWrite20150319",
                    "Effect": "Allow",
                    "Principal": {"Service": "cloudtrail.amazonaws.com"},
                    "Action": "s3:PutObject",
                    "Resource": f"arn:aws:s3:::{bucket_name}/cloudtrail/AWSLogs/{account_id}/*",
                    "Condition": {"StringEquals": {"s3:x-amz-acl": "bucket-owner-full-control"}}
                },
                {
                    "Sid": "AWSConfigBucketPermissionsCheck",
                    "Effect": "Allow",
                    "Principal": {"Service": "config.amazonaws.com"},
                    "Action": "s3:GetBucketAcl",
                    "Resource": f"arn:aws:s3:::{bucket_name}"
                },
                {
                    "Sid": "AWSConfigBucketDelivery",
                    "Effect": "Allow",
                    "Principal": {"Service": "config.amazonaws.com"},
                    "Action": "s3:PutObject",
                    "Resource": f"arn:aws:s3:::{bucket_name}/config-logs/AWSLogs/{account_id}/Config/*",
                    "Condition": {"StringEquals": {"s3:x-amz-acl": "bucket-owner-full-control"}}
                }
            ]
        }
        
        s3.put_bucket_policy(Bucket=bucket_name, Policy=json.dumps(policy))
        logger.info("Bucket policy updated.")

        # 2. Enable CloudTrail
        logger.info("Enabling AWS CloudTrail...")
        cloudtrail = boto3.client('cloudtrail', region_name=region)
        trail_name = 'aegis-main-trail'
        
        try:
            cloudtrail.create_trail(
                Name=trail_name,
                S3BucketName=bucket_name,
                S3KeyPrefix='cloudtrail',
                IsMultiRegionTrail=True
            )
            logger.info("CloudTrail created.")
        except cloudtrail.exceptions.TrailAlreadyExistsException:
            logger.info("CloudTrail already exists.")
            
        cloudtrail.start_logging(Name=trail_name)
        logger.info("CloudTrail logging started.")

        # 3. Enable GuardDuty
        logger.info("Enabling Amazon GuardDuty...")
        guardduty = boto3.client('guardduty', region_name=region)
        detectors = guardduty.list_detectors()['DetectorIds']
        if not detectors:
            guardduty.create_detector(Enable=True)
            logger.info("GuardDuty detector created and enabled.")
        else:
            logger.info("GuardDuty is already enabled.")

        # 4. Enable AWS Config (using Service Linked Role)
        logger.info("Enabling AWS Config...")
        config = boto3.client('config', region_name=region)
        lab_role_arn = f"arn:aws:iam::{account_id}:role/aws-service-role/config.amazonaws.com/AWSServiceRoleForConfig"
        
        try:
            config.put_configuration_recorder(
                ConfigurationRecorder={
                    'name': 'default',
                    'roleARN': lab_role_arn,
                    'recordingGroup': {
                        'allSupported': True,
                        'includeGlobalResourceTypes': True
                    }
                }
            )
            logger.info("Config recorder created.")
            
            config.put_delivery_channel(
                DeliveryChannel={
                    'name': 'default',
                    's3BucketName': bucket_name,
                    's3KeyPrefix': 'config-logs'
                }
            )
            logger.info("Config delivery channel created.")
            
            config.start_configuration_recorder(ConfigurationRecorderName='default')
            logger.info("Config recorder started.")
        except Exception as e:
            logger.error(f"Error setting up AWS Config: {e}")

        logger.info("Security services enabled successfully.")

    except Exception as e:
        logger.error(f"Error enabling security services: {str(e)}")
        raise

if __name__ == "__main__":
    enable_security_services()
