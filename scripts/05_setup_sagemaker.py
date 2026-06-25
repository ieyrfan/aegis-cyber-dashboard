import boto3
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_sagemaker():
    try:
        sts = boto3.client('sts')
        account_id = sts.get_caller_identity()['Account']
        region = 'us-east-1'
        
        lab_role_arn = f"arn:aws:iam::{account_id}:role/LabRole"
        
        sm = boto3.client('sagemaker', region_name=region)
        instance_name = 'aegis-predictive-brain'
        
        logger.info(f"Checking if SageMaker Notebook Instance '{instance_name}' exists...")
        try:
            sm.describe_notebook_instance(NotebookInstanceName=instance_name)
            logger.info("Notebook instance already exists.")
        except sm.exceptions.ClientError as e:
            if 'RecordNotFound' in str(e) or 'ValidationException' in str(e):
                logger.info("Creating SageMaker Notebook Instance...")
                sm.create_notebook_instance(
                    NotebookInstanceName=instance_name,
                    InstanceType='ml.t3.medium',
                    RoleArn=lab_role_arn,
                    VolumeSizeInGB=5,
                    DirectInternetAccess='Enabled'
                )
                logger.info("Creation initiated. This usually takes 5-10 minutes.")
            else:
                raise
                
    except Exception as e:
        logger.error(f"Error setting up SageMaker: {str(e)}")
        raise

if __name__ == "__main__":
    setup_sagemaker()
