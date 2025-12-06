# Google Cloud Functions - Quick Start

This directory contains serverless implementations of all MCP tools.

## 🚀 Quick Deploy

```bash
# 1. Set your GCP project
export GCP_PROJECT_ID=your-project-id

# 2. Ensure Supabase credentials are in ../.env
# (The script will load them automatically)

# 3. Deploy
./deploy.sh

# 4. Copy the function URLs

# 5. Update ../.env
USE_GCF=true
GCF_ENDPOINT_BASE=https://your-region-your-project.cloudfunctions.net
```

## 📁 Files

- **main.py** - All 7 Cloud Function endpoints
- **requirements.txt** - Dependencies for GCF runtime
- **deploy.sh** - Automated deployment script
- **.gcloudignore** - Files excluded from deployment

## 🔧 Configuration

Edit `deploy.sh` to customize:
- Memory allocation (default: 256MB)
- Timeout (default: 60s)
- Region (default: us-central1)
- Runtime (default: python311)

## 📚 Full Documentation

See [GCF_DEPLOYMENT.md](../GCF_DEPLOYMENT.md) for complete guide.

## 🆘 Troubleshooting

```bash
# View logs
gcloud functions logs read query_database --region=us-central1

# Test health
curl YOUR_FUNCTION_URL/health_check

# Redeploy single function
gcloud functions deploy query_database \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=query_database \
  --trigger-http \
  --allow-unauthenticated
```

