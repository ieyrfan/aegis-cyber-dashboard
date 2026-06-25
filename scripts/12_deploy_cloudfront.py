import boto3
import time
import sys

def deploy_cloudfront():
    cloudfront = boto3.client('cloudfront', region_name='us-east-1')
    origin_domain = "aegis-dashboard-339713134071.s3-website-us-east-1.amazonaws.com"
    caller_reference = str(time.time())

    print(f"Deploying CloudFront Distribution for origin: {origin_domain}")

    dist_config = {
        'CallerReference': caller_reference,
        'Aliases': {'Quantity': 0},
        'DefaultRootObject': 'index.html',
        'Origins': {
            'Quantity': 1,
            'Items': [
                {
                    'Id': 'S3-Website',
                    'DomainName': origin_domain,
                    'CustomOriginConfig': {
                        'HTTPPort': 80,
                        'HTTPSPort': 443,
                        'OriginProtocolPolicy': 'http-only',
                        'OriginSslProtocols': {'Quantity': 1, 'Items': ['TLSv1.2']}
                    }
                }
            ]
        },
        'DefaultCacheBehavior': {
            'TargetOriginId': 'S3-Website',
            'ViewerProtocolPolicy': 'redirect-to-https',
            'AllowedMethods': {
                'Quantity': 2,
                'Items': ['HEAD', 'GET'],
                'CachedMethods': {'Quantity': 2, 'Items': ['HEAD', 'GET']}
            },
            'ForwardedValues': {
                'QueryString': False,
                'Cookies': {'Forward': 'none'}
            },
            'MinTTL': 0,
            'DefaultTTL': 0, # Don't cache heavily for development
            'MaxTTL': 86400
        },
        'Comment': 'AEGIS Dashboard CDN (HTTPS)',
        'Enabled': True,
        'ViewerCertificate': {
            'CloudFrontDefaultCertificate': True
        }
    }

    try:
        response = cloudfront.create_distribution(DistributionConfig=dist_config)
        domain_name = response['Distribution']['DomainName']
        dist_id = response['Distribution']['Id']
        print("\n=========================================")
        print("CLOUDFRONT DEPLOYMENT INITIATED SUCCESSFUL!")
        print(f"Distribution ID: {dist_id}")
        print(f"Secure HTTPS URL: https://{domain_name}")
        print("=========================================")
        print("Note: CloudFront deployments can take 3-5 minutes to become fully active.")
    except Exception as e:
        print(f"FAILED TO DEPLOY CLOUDFRONT: {e}")
        sys.exit(1)

if __name__ == "__main__":
    deploy_cloudfront()
