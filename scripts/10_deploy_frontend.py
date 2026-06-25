import boto3
import os
import mimetypes
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def deploy_frontend():
    try:
        s3 = boto3.client('s3', region_name='us-east-1')
        bucket_name = 'aegis-dashboard-339713134071'
        dist_dir = 'dashboard/dist'
        
        logger.info(f"Configuring static website hosting for bucket: {bucket_name}")
        s3.put_bucket_website(
            Bucket=bucket_name,
            WebsiteConfiguration={
                'IndexDocument': {'Suffix': 'index.html'},
                'ErrorDocument': {'Key': 'index.html'}
            }
        )
        
        logger.info("Applying public read bucket policy...")
        bucket_policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Sid": "PublicReadGetObject",
                    "Effect": "Allow",
                    "Principal": "*",
                    "Action": "s3:GetObject",
                    "Resource": f"arn:aws:s3:::{bucket_name}/*"
                }
            ]
        }
        import json
        s3.put_bucket_policy(
            Bucket=bucket_name,
            Policy=json.dumps(bucket_policy)
        )
        
        logger.info("Uploading frontend files to S3...")
        for root, dirs, files in os.walk(dist_dir):
            for file in files:
                local_path = os.path.join(root, file)
                s3_key = os.path.relpath(local_path, dist_dir).replace('\\', '/')
                
                content_type = mimetypes.guess_type(local_path)[0] or 'binary/octet-stream'
                if file.endswith('.css'):
                    content_type = 'text/css'
                elif file.endswith('.js'):
                    content_type = 'application/javascript'
                    
                s3.upload_file(
                    local_path, 
                    bucket_name, 
                    s3_key,
                    ExtraArgs={'ContentType': content_type}
                )
                logger.info(f"Uploaded: {s3_key}")
                
        website_url = f"http://{bucket_name}.s3-website-us-east-1.amazonaws.com"
        logger.info("=========================================")
        logger.info("FRONTEND DEPLOYMENT SUCCESSFUL!")
        logger.info(f"Dashboard URL: {website_url}")
        logger.info("=========================================")
        
        # Save URL
        with open('dashboard_url.txt', 'w') as f:
            f.write(website_url)

    except Exception as e:
        logger.error(f"Error deploying frontend: {str(e)}")
        raise

if __name__ == "__main__":
    deploy_frontend()
