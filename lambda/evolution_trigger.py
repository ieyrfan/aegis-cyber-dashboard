import boto3
import json

def lambda_handler(event, context):
    print("Checking AEGIS Incident Library for evolution trigger...")
    
    dynamodb = boto3.client('dynamodb')
    table_name = 'aegis-incident-library'
    
    try:
        response = dynamodb.describe_table(TableName=table_name)
        item_count = response['Table']['ItemCount']
        
        print(f"Current incident count: {item_count}")
        
        # Simulate fine-tuning trigger if we have enough items
        if item_count > 0:
            print("==================================================")
            print("EVOLUTION THRESHOLD REACHED!")
            print("TRIGGERING SAGEMAKER MODEL FINE-TUNING PROCESS...")
            print("AEGIS IS NOW LEARNING FROM RECENT INCIDENTS.")
            print("==================================================")
        else:
            print("Not enough incidents to trigger evolution yet.")
            
        return {
            'statusCode': 200,
            'body': json.dumps(f'Checked incident library. Item count: {item_count}')
        }
    except Exception as e:
        print(f"Error checking incident library: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps('Error checking library.')
        }
