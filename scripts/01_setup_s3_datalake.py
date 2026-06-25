import boto3
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_datalake():
    try:
        sts = boto3.client('sts')
        account_id = sts.get_caller_identity()['Account']
        
        s3 = boto3.client('s3', region_name='us-east-1')
        bucket_name = f'aegis-security-datalake-{account_id}'
        
        logger.info(f"Attempting to create S3 Data Lake bucket: {bucket_name}")
        
        # In us-east-1, LocationConstraint is not needed.
        try:
            s3.create_bucket(Bucket=bucket_name)
            logger.info("Bucket created successfully.")
        except s3.exceptions.BucketAlreadyOwnedByYou:
            logger.info("Bucket already exists and is owned by you.")
        
        # Block Public Access
        logger.info("Applying Block Public Access settings...")
        s3.put_public_access_block(
            Bucket=bucket_name,
            PublicAccessBlockConfiguration={
                'BlockPublicAcls': True,
                'IgnorePublicAcls': True,
                'BlockPublicPolicy': True,
                'RestrictPublicBuckets': True
            }
        )
        
        # Enable default encryption
        logger.info("Enabling default encryption (SSE-S3)...")
        s3.put_bucket_encryption(
            Bucket=bucket_name,
            ServerSideEncryptionConfiguration={
                'Rules': [{'ApplyServerSideEncryptionByDefault': {'SSEAlgorithm': 'AES256'}}]
            }
        )
        
        # Create folder structure (empty objects with trailing slash)
        folders = ['cloudtrail/', 'vpc-flow-logs/', 'external-logs/', 'config-logs/']
        for folder in folders:
            s3.put_object(Bucket=bucket_name, Key=folder)
            logger.info(f"Created logical folder: {folder}")
            
        logger.info("Data Lake setup completed successfully.")
        return bucket_name

    except Exception as e:
        logger.error(f"Error setting up data lake: {str(e)}")
        raise

if __name__ == "__main__":
    setup_datalake()
