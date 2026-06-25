import boto3
import zipfile
import os
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def deploy_config_rule():
    try:
        sts = boto3.client('sts')
        account_id = sts.get_caller_identity()['Account']
        region = 'us-east-1'
        
        lab_role_arn = f"arn:aws:iam::{account_id}:role/LabRole"
        
        # 1. Zip Lambda function
        logger.info("Zipping Lambda function...")
        lambda_zip_path = 'config_custom_rule.zip'
        with zipfile.ZipFile(lambda_zip_path, 'w') as zipf:
            zipf.write('lambda/config_custom_rule.py', arcname='config_custom_rule.py')
            
        with open(lambda_zip_path, 'rb') as f:
            zipped_code = f.read()

        # 2. Deploy Lambda function
        logger.info("Deploying Lambda function...")
        lambda_client = boto3.client('lambda', region_name=region)
        function_name = 'aegis-config-rule-data-classification'
        
        try:
            response = lambda_client.create_function(
                FunctionName=function_name,
                Runtime='python3.9',
                Role=lab_role_arn,
                Handler='config_custom_rule.lambda_handler',
                Code={'ZipFile': zipped_code},
                Timeout=15
            )
            function_arn = response['FunctionArn']
            logger.info(f"Lambda function created: {function_arn}")
        except lambda_client.exceptions.ResourceConflictException:
            logger.info("Lambda function already exists. Updating code...")
            response = lambda_client.update_function_code(
                FunctionName=function_name,
                ZipFile=zipped_code
            )
            function_arn = lambda_client.get_function(FunctionName=function_name)['Configuration']['FunctionArn']
            logger.info(f"Lambda function updated: {function_arn}")
            
        # Give IAM/Lambda time to propagate permissions if needed
        time.sleep(2)
        
        # Add permissions to Lambda so Config can invoke it
        try:
            lambda_client.add_permission(
                FunctionName=function_name,
                StatementId='AllowConfigInvoke',
                Action='lambda:InvokeFunction',
                Principal='config.amazonaws.com'
            )
            logger.info("Added invoke permissions to Lambda for AWS Config.")
        except lambda_client.exceptions.ResourceConflictException:
            logger.info("Lambda invoke permission already exists.")

        # 3. Create AWS Config Custom Rule
        logger.info("Creating AWS Config Custom Rule...")
        config = boto3.client('config', region_name=region)
        rule_name = 'data-classification-tag-check'
        
        try:
            config.put_config_rule(
                ConfigRule={
                    'ConfigRuleName': rule_name,
                    'Description': 'Checks if EC2 instances have data-classification tag',
                    'Scope': {
                        'ComplianceResourceTypes': ['AWS::EC2::Instance']
                    },
                    'Source': {
                        'Owner': 'CUSTOM_LAMBDA',
                        'SourceIdentifier': function_arn,
                        'SourceDetails': [
                            {
                                'EventSource': 'aws.config',
                                'MessageType': 'ConfigurationItemChangeNotification'
                            }
                        ]
                    },
                    'ConfigRuleState': 'ACTIVE'
                }
            )
            logger.info("AWS Config custom rule created successfully.")
        except Exception as e:
            logger.error(f"Error creating config rule: {e}")
            raise

        # Cleanup zip
        os.remove(lambda_zip_path)
        logger.info("Deployment completed successfully.")

    except Exception as e:
        logger.error(f"Error during deployment: {str(e)}")
        raise

if __name__ == "__main__":
    deploy_config_rule()
