import boto3
import time
import zipfile
import os

def deploy_infrastructure():
    print("=========================================")
    print("  AEGIS IaC DEPLOYMENT SCRIPT            ")
    print("=========================================")
    
    sts = boto3.client('sts')
    account_id = sts.get_caller_identity()['Account']
    region = boto3.session.Session().region_name or 'us-east-1'
    
    # LabRole ARN
    lab_role_arn = f"arn:aws:iam::{account_id}:role/LabRole"
    
    # 1. Create Deployment Bucket
    s3 = boto3.client('s3', region_name=region)
    deploy_bucket = f"aegis-deployments-{account_id}"
    
    print(f"[*] Ensuring deployment bucket exists: {deploy_bucket}")
    try:
        s3.head_bucket(Bucket=deploy_bucket)
    except:
        if region == 'us-east-1':
            s3.create_bucket(Bucket=deploy_bucket)
        else:
            s3.create_bucket(Bucket=deploy_bucket, CreateBucketConfiguration={'LocationConstraint': region})
        print("    -> Created deployment bucket.")

    # 2. Package Lambda
    print("[*] Packaging Lambda function...")
    zip_path = 'orchestrator.zip'
    with zipfile.ZipFile(zip_path, 'w') as zf:
        zf.write('lambda/aegis_orchestrator.py', 'aegis_orchestrator.py')
    
    print("[*] Uploading Lambda package to S3...")
    s3.upload_file(zip_path, deploy_bucket, 'orchestrator.zip')
    
    # 3. Deploy CloudFormation Stack
    cfn = boto3.client('cloudformation', region_name=region)
    stack_name = 'AEGIS-Security-SOC'
    
    with open('cloudformation/aegis-template.yaml', 'r') as f:
        template_body = f.read()
        
    print(f"[*] Deploying CloudFormation Stack: {stack_name}...")
    
    try:
        cfn.create_stack(
            StackName=stack_name,
            TemplateBody=template_body,
            Parameters=[
                {'ParameterKey': 'LabRoleArn', 'ParameterValue': lab_role_arn},
                {'ParameterKey': 'DeploymentBucketName', 'ParameterValue': deploy_bucket},
                {'ParameterKey': 'DeploymentPackageKey', 'ParameterValue': 'orchestrator.zip'}
            ],
            Capabilities=['CAPABILITY_NAMED_IAM']
        )
        print("    -> Stack creation initiated. Waiting for completion (this takes a few minutes)...")
        
        waiter = cfn.get_waiter('stack_create_complete')
        waiter.wait(StackName=stack_name)
        
        print("\n=========================================")
        print("  DEPLOYMENT SUCCESSFUL!                 ")
        print("=========================================")
        
        response = cfn.describe_stacks(StackName=stack_name)
        outputs = response['Stacks'][0].get('Outputs', [])
        for output in outputs:
            print(f"{output['OutputKey']}: {output['OutputValue']}")
            
    except cfn.exceptions.AlreadyExistsException:
        print(f"    -> Stack {stack_name} already exists. Updating...")
        try:
            cfn.update_stack(
                StackName=stack_name,
                TemplateBody=template_body,
                Parameters=[
                    {'ParameterKey': 'LabRoleArn', 'ParameterValue': lab_role_arn},
                    {'ParameterKey': 'DeploymentBucketName', 'ParameterValue': deploy_bucket},
                    {'ParameterKey': 'DeploymentPackageKey', 'ParameterValue': 'orchestrator.zip'}
                ],
                Capabilities=['CAPABILITY_NAMED_IAM']
            )
            waiter = cfn.get_waiter('stack_update_complete')
            waiter.wait(StackName=stack_name)
            print("\n=========================================")
            print("  UPDATE SUCCESSFUL!                     ")
            print("=========================================")
        except Exception as e:
            if "No updates are to be performed" in str(e):
                print("    -> No changes detected in infrastructure.")
            else:
                print(f"Error updating stack: {e}")
    except Exception as e:
        print(f"Error creating stack: {e}")
        
    # Cleanup local zip
    if os.path.exists(zip_path):
        os.remove(zip_path)

if __name__ == '__main__':
    deploy_infrastructure()
