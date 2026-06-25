import boto3
import json
import logging
import datetime
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def simulate_external_data():
    try:
        sts = boto3.client('sts')
        account_id = sts.get_caller_identity()['Account']
        bucket_name = f'aegis-security-datalake-{account_id}'
        region = 'us-east-1'
        
        s3 = boto3.client('s3', region_name=region)
        
        # 1. Simulate Azure AD Logs
        azure_ad_log = {
            "time": datetime.datetime.now().isoformat(),
            "identity": "john.doe@example.com",
            "action": "Sign-in",
            "status": "Success",
            "ipAddress": "192.168.1.50",
            "location": "Kuala Lumpur, MY"
        }
        
        ad_file_name = f"azure_ad_log_{int(datetime.datetime.now().timestamp())}.json"
        
        with open(ad_file_name, 'w') as f:
            json.dump(azure_ad_log, f)
            
        logger.info("Uploading simulated Azure AD log...")
        s3.upload_file(ad_file_name, bucket_name, f'external-logs/azure-ad/{ad_file_name}')
        os.remove(ad_file_name)
        
        # 2. Simulate Threat Intel Feed
        threat_intel_feed = {
            "source": "AlienVault OTX",
            "indicators": [
                {"type": "IPv4", "indicator": "203.0.113.50", "confidence": "high"},
                {"type": "URL", "indicator": "http://malicious-c2-server.com", "confidence": "high"}
            ],
            "timestamp": datetime.datetime.now().isoformat()
        }
        
        threat_file_name = f"threat_intel_{int(datetime.datetime.now().timestamp())}.json"
        
        with open(threat_file_name, 'w') as f:
            json.dump(threat_intel_feed, f)
            
        logger.info("Uploading simulated Threat Intel feed...")
        s3.upload_file(threat_file_name, bucket_name, f'external-logs/threat-intel/{threat_file_name}')
        os.remove(threat_file_name)
        
        logger.info("External data simulation completed successfully.")

    except Exception as e:
        logger.error(f"Error simulating external data: {str(e)}")
        raise

if __name__ == "__main__":
    simulate_external_data()
