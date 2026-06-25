import boto3
import zipfile
import os
import logging
import time
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def deploy_orchestrator():
    try:
        sts = boto3.client('sts')
        account_id = sts.get_caller_identity()['Account']
        region = 'us-east-1'
        
        lab_role_arn = f"arn:aws:iam::{account_id}:role/LabRole"
        
        # 1. Zip Lambda function
        logger.info("Zipping AEGIS Orchestrator Lambda function...")
        lambda_zip_path = 'aegis_orchestrator.zip'
        with zipfile.ZipFile(lambda_zip_path, 'w') as zipf:
            zipf.write('lambda/aegis_orchestrator.py', arcname='aegis_orchestrator.py')
            
        with open(lambda_zip_path, 'rb') as f:
            zipped_code = f.read()

        # 2. Deploy Lambda function
        logger.info("Deploying Orchestrator Lambda function...")
        lambda_client = boto3.client('lambda', region_name=region)
        function_name = 'aegis-orchestrator'
        
        try:
            response = lambda_client.create_function(
                FunctionName=function_name,
                Runtime='python3.9',
                Role=lab_role_arn,
                Handler='aegis_orchestrator.lambda_handler',
                Code={'ZipFile': zipped_code},
                Timeout=30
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
            
        time.sleep(2)
        
        # Add permissions to Lambda so EventBridge can invoke it
        try:
            lambda_client.add_permission(
                FunctionName=function_name,
                StatementId='AllowEventBridgeInvoke',
                Action='lambda:InvokeFunction',
                Principal='events.amazonaws.com'
            )
            logger.info("Added invoke permissions to Lambda for EventBridge.")
        except lambda_client.exceptions.ResourceConflictException:
            logger.info("Lambda invoke permission already exists.")

        # 3. Create EventBridge Rule for GuardDuty
        logger.info("Creating EventBridge Rule for GuardDuty findings...")
        events = boto3.client('events', region_name=region)
        rule_name = 'aegis-guardduty-trigger'
        
        event_pattern = {
            "source": ["aws.guardduty"],
            "detail-type": ["GuardDuty Finding"]
        }
        
        response = events.put_rule(
            Name=rule_name,
            EventPattern=json.dumps(event_pattern),
            State='ENABLED',
            Description='Triggers AEGIS Orchestrator on GuardDuty findings'
        )
        rule_arn = response['RuleArn']
        
        # Add Lambda as target
        events.put_targets(
            Rule=rule_name,
            Targets=[
                {
                    'Id': 'AegisOrchestratorTarget',
                    'Arn': function_arn
                }
            ]
        )
        logger.info("EventBridge Rule and Target configured successfully.")

        os.remove(lambda_zip_path)
        logger.info("AEGIS Orchestrator deployment completed successfully.")

    except Exception as e:
        logger.error(f"Error during deployment: {str(e)}")
        raise

if __name__ == "__main__":
    deploy_orchestrator()
