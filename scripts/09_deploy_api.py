import boto3
import zipfile
import os
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def deploy_api():
    try:
        sts = boto3.client('sts')
        account_id = sts.get_caller_identity()['Account']
        region = 'us-east-1'
        
        lab_role_arn = f"arn:aws:iam::{account_id}:role/LabRole"
        
        logger.info("Zipping AEGIS API Lambda function...")
        lambda_zip_path = 'aegis_api.zip'
        with zipfile.ZipFile(lambda_zip_path, 'w') as zipf:
            zipf.write('lambda/aegis_api.py', arcname='aegis_api.py')
            
        with open(lambda_zip_path, 'rb') as f:
            zipped_code = f.read()

        logger.info("Deploying API Lambda function...")
        lambda_client = boto3.client('lambda', region_name=region)
        function_name = 'aegis-api'
        
        try:
            response = lambda_client.create_function(
                FunctionName=function_name,
                Runtime='python3.9',
                Role=lab_role_arn,
                Handler='aegis_api.lambda_handler',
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
            
        time.sleep(2)
        
        # Add Function URL
        logger.info("Configuring Lambda Function URL...")
        try:
            url_response = lambda_client.create_function_url_config(
                FunctionName=function_name,
                AuthType='NONE',
                Cors={'AllowOrigins': ['*']}
            )
            api_url = url_response['FunctionUrl']
            logger.info(f"Function URL Configured: {api_url}")
        except lambda_client.exceptions.ResourceConflictException:
            url_response = lambda_client.get_function_url_config(FunctionName=function_name)
            api_url = url_response['FunctionUrl']
            logger.info(f"Function URL already exists: {api_url}")
            
        # Add permission for public access to URL
        try:
            lambda_client.add_permission(
                FunctionName=function_name,
                StatementId='AllowPublicInvoke',
                Action='lambda:InvokeFunctionUrl',
                Principal='*',
                FunctionUrlAuthType='NONE'
            )
            logger.info("Added public invoke permissions to Lambda URL.")
        except lambda_client.exceptions.ResourceConflictException:
            logger.info("Public invoke permission already exists.")

        os.remove(lambda_zip_path)
        
        # Save URL to a text file for React app to read during build
        with open('api_url.txt', 'w') as f:
            f.write(api_url)

        logger.info("API deployment completed successfully.")

    except Exception as e:
        logger.error(f"Error during deployment: {str(e)}")
        raise

if __name__ == "__main__":
    deploy_api()
