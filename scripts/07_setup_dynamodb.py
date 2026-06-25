import boto3
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_dynamodb():
    try:
        dynamodb = boto3.client('dynamodb', region_name='us-east-1')
        table_name = 'aegis-incident-library'
        
        logger.info(f"Checking if DynamoDB table '{table_name}' exists...")
        try:
            dynamodb.describe_table(TableName=table_name)
            logger.info("Table already exists.")
        except dynamodb.exceptions.ResourceNotFoundException:
            logger.info("Creating DynamoDB Table for Incident Library...")
            dynamodb.create_table(
                TableName=table_name,
                KeySchema=[
                    {'AttributeName': 'IncidentID', 'KeyType': 'HASH'}
                ],
                AttributeDefinitions=[
                    {'AttributeName': 'IncidentID', 'AttributeType': 'S'}
                ],
                BillingMode='PAY_PER_REQUEST'
            )
            logger.info("Table creation initiated.")
            
    except Exception as e:
        logger.error(f"Error setting up DynamoDB: {str(e)}")
        raise

if __name__ == "__main__":
    setup_dynamodb()
