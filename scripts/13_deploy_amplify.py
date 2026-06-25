import boto3
import zipfile
import os
import urllib.request
import time
import sys

def zipdir(path, ziph):
    # ziph is zipfile handle
    for root, dirs, files in os.walk(path):
        for file in files:
            file_path = os.path.join(root, file)
            # We want the files to be at the root of the zip, not under dist/
            arcname = os.path.relpath(file_path, path)
            ziph.write(file_path, arcname)

def deploy_amplify():
    print("Zipping dist directory...")
    # Change dir to dashboard
    os.chdir('dashboard')
    
    with zipfile.ZipFile('dashboard.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipdir('dist', zipf)
    
    print("Initializing AWS Amplify Client...")
    amplify = boto3.client('amplify', region_name='us-east-1')
    
    print("Finding or creating App...")
    apps = amplify.list_apps()['apps']
    app = next((a for a in apps if a['name'] == 'aegis-dashboard'), None)
    
    if not app:
        app = amplify.create_app(name='aegis-dashboard')['app']
    
    app_id = app['appId']
    
    print("Finding or creating Branch 'main'...")
    branches = amplify.list_branches(appId=app_id)['branches']
    branch = next((b for b in branches if b['branchName'] == 'main'), None)
    
    if not branch:
        branch = amplify.create_branch(appId=app_id, branchName='main')['branch']
        
    print("Creating deployment job...")
    job = amplify.create_deployment(appId=app_id, branchName='main')
    job_id = job['jobId']
    upload_url = job['zipUploadUrl']
    
    print("Uploading zip file to AWS...")
    with open('dashboard.zip', 'rb') as f:
        data = f.read()
        req = urllib.request.Request(upload_url, data=data, method='PUT')
        req.add_header('Content-Type', 'application/zip')
        with urllib.request.urlopen(req) as response:
            if response.status != 200:
                print("Failed to upload zip.")
                sys.exit(1)
                
    print("Starting deployment...")
    amplify.start_deployment(appId=app_id, branchName='main', jobId=job_id)
    
    # Wait for completion
    while True:
        job_status = amplify.get_job(appId=app_id, branchName='main', jobId=job_id)['job']
        status = job_status['summary']['status']
        print(f"Deployment status: {status}")
        if status in ['SUCCEED', 'FAILED']:
            break
        time.sleep(5)
        
    if status == 'SUCCEED':
        print("\n=========================================")
        print("HTTPS DEPLOYMENT SUCCESSFUL!")
        print(f"Your Secure URL: https://main.{app_id}.amplifyapp.com")
        print("=========================================")
    else:
        print("Deployment failed.")

if __name__ == "__main__":
    # Ensure we are in aegis_project root before changing dir
    deploy_amplify()
