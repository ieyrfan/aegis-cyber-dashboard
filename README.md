# AEGIS Cyber Security Dashboard 🛡️🌍

![AEGIS Dashboard](https://img.shields.io/badge/Status-Active-success) ![React](https://img.shields.io/badge/Frontend-React-blue) ![AWS](https://img.shields.io/badge/Cloud-AWS-orange) ![ThreeJS](https://img.shields.io/badge/3D-WebGL-black)

**AEGIS** is a highly advanced, cloud-native Security Operations Center (SOC) dashboard. Designed to mimic "Hollywood-style" hacker interfaces while maintaining production-grade cloud utility, AEGIS provides real-time 3D topology tracking, global threat mapping, and automated AWS infrastructure remediation.

## 🌟 Key Features

* **3D Threat Globe & Topology (WebGL):** Toggle between a Directed Acyclic Graph (DAG) representing AWS infrastructure architecture and a rotating 3D Earth tracking global attack vectors.
* **Autonomous Threat Mitigation:** Integrated Python `boto3` scripts for automated EC2 isolation and S3 bucket public access blocking.
* **Retro Terminal Boot Sequence:** Simulated kernel initialization sequence with interactive Web Audio API sound effects (Keyboard typing and AI Speech synthesis).
* **Infrastructure-as-Code (IaC):** Fully reproducible AWS environment using AWS CloudFormation and automated Python deployment scripts.
* **Serverless Hosting:** Frontend deployed seamlessly via AWS Amplify and S3 Static Hosting.

## 🛠️ Technology Stack

* **Frontend Engine:** React, Vite, CSS3 (Glassmorphism UI)
* **3D Rendering:** `react-force-graph-3d`, `react-globe.gl`, Three.js
* **Cloud Provider:** Amazon Web Services (AWS)
* **Automation & IaC:** Python 3 (Boto3), AWS CloudFormation
* **Hosting:** AWS Amplify (HTTPS CDN)

## 📁 Repository Structure

```text
aegis_project/
├── cloudformation/         # IaC Templates (aegis-template.yaml)
├── dashboard/              # React Frontend Application
│   ├── src/
│   │   ├── Dashboard.jsx   # 3D Globe & Data Visualization
│   │   └── Login.jsx       # Cyberpunk Terminal Login
├── scripts/                # Python Boto3 Deployment & Remediation Scripts
└── lambda/                 # AWS Lambda Functions (Serverless logic)
```

## 🚀 Getting Started

### Prerequisites
* Node.js & npm installed
* AWS CLI configured with active credentials

### Local Development
1. Navigate to the frontend directory:
   ```bash
   cd dashboard
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
   *Login Password: `admin`*

### AWS Cloud Deployment
To deploy the entire infrastructure into your AWS Account, run the master deployment script:
```bash
python scripts/11_deploy_iac.py
python scripts/13_deploy_amplify.py
```

---
*Developed by **ieyrfan** - Pushing the limits of Cloud Architecture & UX Design.*
