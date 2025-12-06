# ☁️ Google Cloud Functions Integration

## Overview

This project now supports **serverless tool execution** using Google Cloud Functions (GCF). Instead of running database operations in your main application process, tools are executed as independent serverless functions on Google Cloud Platform.

## 🎯 Why Use GCF?

### **Scalability Problem (Without GCF)**
```
Your Main App Process
├─ User 1 → Felix → Database Connection 1
├─ User 2 → Professor → Database Connection 2
├─ User 3 → Felix → Database Connection 3
└─ ... (100 users = 100 connections + 100 chat streams)
```

Your single app process handles:
- All chat sessions
- All LLM calls
- All database connections
- All tool executions

**Result:** Resource exhaustion, slow responses, connection limits

### **Solution (With GCF)**
```
Your Main App Process
├─ User 1 → Felix → HTTP Request → GCF Instance 1 → Database
├─ User 2 → Professor → HTTP Request → GCF Instance 2 → Database
├─ User 3 → Felix → HTTP Request → GCF Instance 3 → Database
└─ ... (100 users = 100 independent GCF instances)
```

Your app only handles:
- Chat UI
- LLM orchestration

GCF handles:
- All database operations (auto-scales)
- Connection pooling
- Load distribution
- Fault isolation

**Result:** Infinite scalability, faster responses, lower costs

---

## 🏗️ Architecture

### Local Mode (Default)
```
User → Chainlit → LangGraph → Felix/Professor → tools.py → Supabase
                                                  ↓
                                           Direct DB Access
```

### GCF Mode (Serverless)
```
User → Chainlit → LangGraph → Felix/Professor → tools_gcf.py → HTTP → GCF → Supabase
                                                  ↓                      ↓
                                            HTTP Request          Cloud Function
```

---

## 📦 What's Included

### New Files
```
gcf/
├── main.py              # All 7 Cloud Function endpoints
├── requirements.txt     # GCF dependencies (supabase, flask, etc.)
├── deploy.sh           # Automated deployment script
└── .gcloudignore       # Files to exclude from deployment

graph/
├── tools_gcf.py        # HTTP-based tool implementations
└── tools.py            # GCF-based tools (serverless)
```

### Cloud Functions Deployed
1. **query_database** - Query records with filters
2. **insert_record** - Insert new records
3. **update_record** - Update existing records
4. **delete_record** - Delete records
5. **list_tables** - List available tables
6. **count_records** - Count records with filters
7. **health_check** - Verify service health

---

## 🚀 Deployment Guide

### Prerequisites

1. **Google Cloud Account**
   - Sign up at https://cloud.google.com
   - Create a new project or use existing

2. **Install Google Cloud CLI**
   ```bash
   # macOS
   brew install google-cloud-sdk
   
   # Linux
   curl https://sdk.cloud.google.com | bash
   
   # Windows
   # Download from https://cloud.google.com/sdk/docs/install
   ```

3. **Authenticate**
   ```bash
   gcloud auth login
   gcloud auth application-default login
   ```

4. **Set Project**
   ```bash
   gcloud config set project YOUR_PROJECT_ID
   ```

### Step 1: Configure Environment

Create or update your `.env` file:

```bash
# Existing variables
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=your-anon-key

# NEW: GCF Configuration
USE_GCF=false                    # Set to "true" to enable GCF mode
GCF_ENDPOINT_BASE=               # Will be filled after deployment
GCP_PROJECT_ID=your-project-id   # Your GCP Project ID
GCP_REGION=us-central1           # Region for deployment (optional)
```

### Step 2: Deploy to Google Cloud

```bash
cd gcf
./deploy.sh
```

The script will:
- ✅ Validate gcloud CLI installation
- ✅ Check environment variables
- ✅ Deploy all 7 functions to GCP
- ✅ Display function URLs

**Example Output:**
```
========================================
  ✓ All functions deployed!
========================================

Function URLs:

query_database:
  https://query-database-xxx-uc.a.run.app

insert_record:
  https://insert-record-xxx-uc.a.run.app

... (more URLs)
```

### Step 3: Update Configuration

1. **Copy the base URL** (common part of all function URLs)
   ```
   Example: https://us-central1-your-project.cloudfunctions.net
   ```

2. **Update your `.env` file:**
   ```bash
   USE_GCF=true
   GCF_ENDPOINT_BASE=https://us-central1-your-project.cloudfunctions.net
   ```

3. **Restart your application:**
   ```bash
   chainlit run main.py -w
   ```

### Step 4: Verify Deployment

Test the health check endpoint:

```bash
curl https://YOUR_FUNCTION_URL/health_check
```

Expected response:
```json
{
  "success": true,
  "status": "healthy",
  "service": "MCP Tools Cloud Functions",
  "supabase_configured": true
}
```

---

## 🔄 Switching Between Modes

### Enable GCF Mode
```bash
# In your .env file
USE_GCF=true
```

### Disable GCF Mode (Use Local)
```bash
# In your .env file
USE_GCF=false
```

All tools execute as serverless Cloud Functions - no local mode available.

---

## 💰 Cost Estimation

### Google Cloud Functions Pricing (as of Dec 2025)

**Free Tier (per month):**
- 2 million invocations
- 400,000 GB-seconds of compute time
- 200,000 GHz-seconds of compute time
- 5 GB network egress

**Paid Tier:**
- $0.40 per million invocations
- $0.0000025 per GB-second
- $0.0000100 per GHz-second

### Example Usage
- **10,000 users/month**
- **5 queries per user** = 50,000 invocations
- **Average execution: 200ms, 256MB**

**Cost:** ~$0.02/month (well within free tier)

### Comparison

| Metric | Local Mode | GCF Mode |
|--------|-----------|----------|
| Fixed Cost | Server hosting ($20-100/month) | $0 (pay per use) |
| Scale Cost | Need bigger server | Auto-scales (free tier) |
| Maintenance | Manual updates | Managed by Google |
| Cold Starts | None | ~200-500ms (first call) |
| Connection Limits | 100-1000 | Unlimited (per function) |

---

## 🔧 Configuration Options

### Environment Variables

```bash
# GCF Mode Toggle
USE_GCF=true                    # Enable/disable GCF mode

# GCF Endpoint
GCF_ENDPOINT_BASE=https://...   # Base URL for Cloud Functions

# GCP Configuration
GCP_PROJECT_ID=my-project       # GCP Project ID
GCP_REGION=us-central1          # Deployment region

# Supabase (required for GCF)
SUPABASE_URL=https://...        # Supabase project URL
SUPABASE_KEY=...                # Supabase anon key
```

### Deployment Configuration

Edit `gcf/deploy.sh` to customize:

```bash
RUNTIME="python311"      # Python version
MEMORY="256MB"           # Memory per function
TIMEOUT="60s"            # Maximum execution time
REGION="us-central1"     # Deployment region
```

---

## 🐛 Troubleshooting

### Issue: "gcloud: command not found"
**Solution:** Install Google Cloud CLI
```bash
brew install google-cloud-sdk  # macOS
```

### Issue: "Permission denied"
**Solution:** Enable Cloud Functions API
```bash
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### Issue: "Supabase credentials not found"
**Solution:** Ensure environment variables are exported
```bash
export SUPABASE_URL=your-url
export SUPABASE_KEY=your-key
./deploy.sh
```

### Issue: "Function returns 500 error"
**Solution:** Check Cloud Function logs
```bash
gcloud functions logs read query_database --region=us-central1 --limit=50
```

### Issue: "Connection timeout"
**Solution:** Increase timeout in deploy.sh
```bash
TIMEOUT="120s"  # Increase to 2 minutes
```

### Issue: "Cold start is slow"
**Solution:** Use minimum instances (costs money)
```bash
gcloud functions deploy query_database \
  --min-instances=1  # Keep 1 instance warm
```

---

## 📊 Monitoring

### View Function Logs
```bash
gcloud functions logs read FUNCTION_NAME --region=REGION --limit=50
```

### View Function Metrics
Visit Google Cloud Console:
1. Go to https://console.cloud.google.com
2. Navigate to Cloud Functions
3. Click on a function name
4. View metrics (invocations, latency, errors)

### Set Up Alerts
```bash
# Create alert for high error rate
gcloud alpha monitoring policies create \
  --notification-channels=CHANNEL_ID \
  --display-name="High Error Rate" \
  --condition-display-name="Error Rate > 5%" \
  ...
```

---

## 🔒 Security Best Practices

### 1. **Use Secret Manager** (Production)
Don't set environment variables directly:

```bash
# Store secrets in Secret Manager
gcloud secrets create supabase-url --data-file=- <<< "$SUPABASE_URL"
gcloud secrets create supabase-key --data-file=- <<< "$SUPABASE_KEY"

# Deploy with secrets
gcloud functions deploy query_database \
  --set-secrets="SUPABASE_URL=supabase-url:latest,SUPABASE_KEY=supabase-key:latest"
```

### 2. **Enable Authentication**
Require authentication for function calls:

```bash
# Remove --allow-unauthenticated from deploy.sh
# Add API key verification in main.py
```

### 3. **Use VPC Connector**
Connect to Supabase through private network:

```bash
# Create VPC connector
gcloud compute networks vpc-access connectors create my-connector \
  --region=us-central1 \
  --range=10.8.0.0/28

# Deploy with VPC
gcloud functions deploy query_database \
  --vpc-connector=my-connector
```

### 4. **Rate Limiting**
Add rate limiting in Cloud Functions:

```python
from functools import wraps
from flask import request

def rate_limit(max_calls=100, period=60):
    # Implement rate limiting logic
    pass
```

---

## 🚀 Advanced Usage

### Custom Regions
Deploy to multiple regions for global availability:

```bash
REGIONS=("us-central1" "europe-west1" "asia-east1")

for REGION in "${REGIONS[@]}"; do
  gcloud functions deploy query_database --region=$REGION ...
done
```

### Load Balancing
Use Cloud Load Balancer to distribute traffic:

```bash
# Create load balancer
gcloud compute url-maps create my-lb \
  --default-service=my-backend-service
```

### Custom Domains
Map custom domain to Cloud Functions:

```bash
# Map domain
gcloud beta run domain-mappings create \
  --service=query-database \
  --domain=api.yourdomain.com
```

---

## 📈 Performance Tuning

### Reduce Cold Starts
1. Use minimum instances (costs money)
2. Increase memory allocation
3. Use Gen 2 functions (already enabled)

### Optimize Response Time
1. Enable HTTP/2
2. Use connection pooling
3. Cache frequent queries
4. Use Cloud CDN for static responses

### Batch Operations
For bulk operations, create dedicated batch functions:

```python
@functions_framework.http
def batch_insert(request):
    data = request.get_json()
    records = data.get("records", [])
    # Bulk insert logic
    return jsonify({"success": True, "inserted": len(records)})
```

---

## 🔄 Migration Path

### Step 1: Test in Parallel
Keep both modes running:
```bash
USE_GCF=false  # Test locally first
```

### Step 2: Gradual Rollout
Enable GCF for specific users:
```python
if user.is_beta_tester:
    USE_GCF = True
```

### Step 3: Monitor Performance
Compare metrics between modes:
- Response time
- Error rate
- Cost

### Step 4: Full Migration
Enable for all users:
```bash
USE_GCF=true
```

---

## 📚 Additional Resources

- [Google Cloud Functions Docs](https://cloud.google.com/functions/docs)
- [Supabase Client Library](https://supabase.com/docs/reference/python)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Python Functions Framework](https://github.com/GoogleCloudPlatform/functions-framework-python)

---

## 🆘 Support

### Need Help?
1. Check the troubleshooting section above
2. Review Cloud Function logs
3. Test with health_check endpoint
4. Check network connectivity

### Common Issues
- **Cold starts**: Normal for first request (200-500ms)
- **Timeouts**: Increase TIMEOUT in deploy.sh
- **Memory errors**: Increase MEMORY allocation
- **Rate limits**: Implement request throttling

---

**You now have a production-ready, serverless, infinitely scalable multi-agent system! 🚀**

## Quick Reference

```bash
# Deploy to GCF
cd gcf && ./deploy.sh

# Enable GCF mode
echo "USE_GCF=true" >> .env

# Test health
curl YOUR_FUNCTION_URL/health_check

# View logs
gcloud functions logs read query_database --region=us-central1

# Update function
gcloud functions deploy query_database --region=us-central1 ...
```

