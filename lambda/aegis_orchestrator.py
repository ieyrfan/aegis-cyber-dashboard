import json
import boto3
import datetime
import uuid

def generate_remediation_code(finding_type, resource_id):
    """
    Simulates an LLM generating Boto3 remediation code based on the finding type.
    """
    if "PortProbe" in finding_type:
        return f"""
import boto3
def remediate():
    print("Executing Remediation for PortProbe on {resource_id}")
    ec2 = boto3.client('ec2')
    # Automatically apply a restrictive 'quarantine' security group
    # Note: In a real scenario, we would lookup the actual VPC and SG
    print("Isolating EC2 instance {resource_id}...")
    # ec2.modify_instance_attribute(InstanceId='{resource_id}', Groups=['sg-quarantine-id'])
    print("Instance isolated.")
if __name__ == "__main__":
    remediate()
"""
    elif "CryptoCurrency" in finding_type or "Bitcoin" in finding_type:
        return f"""
import boto3
def remediate():
    print("Executing Remediation for CryptoCurrency Mining on {resource_id}")
    ec2 = boto3.client('ec2')
    # Stop the instance and take a snapshot for forensics
    print("Stopping EC2 instance {resource_id}...")
    # ec2.stop_instances(InstanceIds=['{resource_id}'])
    print("Instance stopped.")
if __name__ == "__main__":
    remediate()
"""
    else:
        return f"""
import boto3
def remediate():
    print("Generic Remediation for {finding_type} on {resource_id}")
    print("Please investigate manually.")
if __name__ == "__main__":
    remediate()
"""

def lambda_handler(event, context):
    print("Received event: " + json.dumps(event))
    
    # Check if this is an EventBridge event from GuardDuty
    if event.get('source') == 'aws.guardduty':
        detail = event.get('detail', {})
        finding_type = detail.get('type', 'Unknown')
        finding_id = detail.get('id', str(uuid.uuid4()))
        
        # Extract resource ID (simplified for PoC)
        resource_type = detail.get('resource', {}).get('resourceType', 'Unknown')
        resource_id = "unknown-resource"
        if resource_type == 'Instance':
            resource_id = detail.get('resource', {}).get('instanceDetails', {}).get('instanceId', 'i-unknown')
            
        print(f"Orchestrator activated for Finding: {finding_type} on {resource_id}")
        
        # Create Auto-Blocking Remediation Script (Real Boto3)
        print("Generating auto-blocking remediation script...")
        if "S3" in finding_type:
            remediation_code = f"""import boto3
s3 = boto3.client('s3')
print('Auto-Remediation: Restoring S3 Block Public Access for bucket {resource_id}')
try:
    s3.put_public_access_block(
        Bucket='{resource_id}',
        PublicAccessBlockConfiguration={{
            'BlockPublicAcls': True,
            'IgnorePublicAcls': True,
            'BlockPublicPolicy': True,
            'RestrictPublicBuckets': True
        }}
    )
    print('S3 Bucket successfully secured.')
except Exception as e:
    print('Error securing bucket:', e)
"""
        else:
            remediation_code = f"""import boto3
ec2 = boto3.client('ec2')
print('Auto-Remediation: Isolating EC2 Instance {resource_id}')
try:
    # Get VPC of instance to create an isolation SG
    response = ec2.describe_instances(InstanceIds=['{resource_id}'])
    vpc_id = response['Reservations'][0]['Instances'][0]['VpcId']
    
    # Create empty security group (no ingress)
    sg_res = ec2.create_security_group(GroupName='AEGIS-ISOLATION-{finding_id}', Description='Isolates compromised instance', VpcId=vpc_id)
    sg_id = sg_res['GroupId']
    
    # Remove all egress rules from the isolation group
    ec2.revoke_security_group_egress(GroupId=sg_id, IpPermissions=[{{'IpProtocol': '-1', 'IpRanges': [{{'CidrIp': '0.0.0.0/0'}}]}}])
    
    # Attach isolation group to instance
    ec2.modify_instance_attribute(InstanceId='{resource_id}', Groups=[sg_id])
    print('Instance successfully isolated from network.')
except Exception as e:
    print('Error isolating instance:', e)
"""

        s3 = boto3.client('s3')
        timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        import os
        bucket_name = os.environ.get('DATALAKE_BUCKET', 'aegis-security-datalake-339713134071')
        file_key = f"generated-remediations/remediation_{finding_id}_{timestamp}.py"
        
        s3.put_object(
            Bucket=bucket_name,
            Key=file_key,
            Body=remediation_code
        )
        print("Remediation script saved to S3.")

        # Attempt to publish to SNS for Alerting (God-Tier Feature)
        try:
            sns = boto3.client('sns')
            topic_arn = os.environ.get('SNS_TOPIC_ARN')
            if not topic_arn:
                topic_name = 'AEGIS-Security-Alerts'
                topic_response = sns.create_topic(Name=topic_name)
                topic_arn = topic_response['TopicArn']
            
            message = f"AEGIS ALERT\nSeverity: HIGH\nThreat: {finding_type}\nResource: {resource_id}\nAuto-Remediation Script Generated: {file_key}"
            sns.publish(
                TopicArn=topic_arn,
                Message=message,
                Subject="CRITICAL SECURITY INCIDENT DETECTED"
            )
            print("SNS Alert published successfully.")
        except Exception as e:
            print(f"Failed to publish SNS alert: {e}")

        # Log to DynamoDB for Self-Evolving Loop
        dynamodb = boto3.client('dynamodb')
        print("Logging incident to DynamoDB...")
        dynamodb.put_item(
            TableName='aegis-incident-library',
            Item={
                'IncidentID': {'S': finding_id},
                'FindingType': {'S': finding_type},
                'ResourceID': {'S': resource_id},
                'Timestamp': {'S': timestamp},
                'RemediationScriptS3Path': {'S': f"s3://{bucket_name}/{file_key}"}
            }
        )
        print("Incident logged successfully.")
        
        # Export latest incidents to S3 for Dashboard (Bypassing Lambda URL restrictions)
        try:
            response = dynamodb.scan(TableName='aegis-incident-library')
            items = response.get('Items', [])
            items.sort(key=lambda x: x.get('Timestamp', {}).get('S', ''), reverse=True)
            
            s3.put_object(
                Bucket='aegis-dashboard-339713134071',
                Key='incidents.json',
                Body=json.dumps({'incidents': items}),
                ContentType='application/json'
            )
            print("Exported incidents.json to Dashboard S3 bucket.")
        except Exception as e:
            print(f"Failed to export incidents.json: {e}")
            
        return {
            'statusCode': 200,
            'body': json.dumps(f'Successfully generated remediation script and logged to DynamoDB: {file_key}')
        }
    
    return {
        'statusCode': 400,
        'body': json.dumps('Event source not supported by AEGIS Orchestrator yet.')
    }
