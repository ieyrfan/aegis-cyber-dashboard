import boto3
import zipfile
import os
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def deploy_evolution_trigger():
    try:
        sts = boto3.client('sts')
        account_id = sts.get_caller_identity()['Account']
        region = 'us-east-1'
        
        lab_role_arn = f"arn:aws:iam::{account_id}:role/LabRole"
        
        logger.info("Zipping Evolution Trigger Lambda function...")
        lambda_zip_path = 'evolution_trigger.zip'
        with zipfile.ZipFile(lambda_zip_path, 'w') as zipf:
            zipf.write('lambda/evolution_trigger.py', arcname='evolution_trigger.py')
            
        with open(lambda_zip_path, 'rb') as f:
            zipped_code = f.read()

        logger.info("Deploying Evolution Trigger Lambda function...")
        lambda_client = boto3.client('lambda', region_name=region)
        function_name = 'aegis-evolution-trigger'
        
        try:
            response = lambda_client.create_function(
                FunctionName=function_name,
                Runtime='python3.9',
                Role=lab_role_arn,
                Handler='evolution_trigger.lambda_handler',
                Code={'ZipFile': zipped_code},
                Timeout=15
            )
            function_arn = response['FunctionArn']
            logger.info(f"Lambda function created: {function_arn}")
        except lambda_client.exceptions.ResourceConflictException:
            logger.info("Lambda function already exists. Updating code...")
            lambda_client.update_function_code(
                FunctionName=function_name,
                ZipFile=zipped_code
            )
            function_arn = lambda_client.get_function(FunctionName=function_name)['Configuration']['FunctionArn']
            logger.info(f"Lambda function updated: {function_arn}")
            
        time.sleep(2)
        
        os.remove(lambda_zip_path)
        logger.info("Evolution Trigger deployment completed successfully.")

    except Exception as e:
        logger.error(f"Error during deployment: {str(e)}")
        raise

if __name__ == "__main__":
    deploy_evolution_trigger()
