#!/bin/bash

# Google Cloud Functions Deployment Script
# This script deploys all 6 MCP tool functions to Google Cloud

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  GCF Deployment - MCP Tools${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ Error: gcloud CLI is not installed${NC}"
    echo "Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Configuration
PROJECT_ID="${GCP_PROJECT_ID:-}"
REGION="${GCP_REGION:-us-central1}"
RUNTIME="python311"
MEMORY="256MB"
TIMEOUT="60s"

# Check if project ID is set
if [ -z "$PROJECT_ID" ]; then
    echo -e "${YELLOW}⚠️  GCP_PROJECT_ID not set${NC}"
    echo "Please set it: export GCP_PROJECT_ID=your-project-id"
    echo ""
    echo "Or provide it now:"
    read -p "Enter your GCP Project ID: " PROJECT_ID
    
    if [ -z "$PROJECT_ID" ]; then
        echo -e "${RED}❌ Project ID is required${NC}"
        exit 1
    fi
fi

# Check for environment variables
if [ -z "$SUPABASE_URL" ] || [ -z "$SUPABASE_KEY" ]; then
    echo -e "${YELLOW}⚠️  Supabase credentials not found in environment${NC}"
    echo "Please set SUPABASE_URL and SUPABASE_KEY in your .env file"
    echo ""
    
    # Try to load from parent .env
    if [ -f "../.env" ]; then
        echo "Loading from ../.env"
        export $(grep -v '^#' ../.env | xargs)
    fi
    
    if [ -z "$SUPABASE_URL" ] || [ -z "$SUPABASE_KEY" ]; then
        echo -e "${RED}❌ Supabase credentials are required${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✓ Configuration:${NC}"
echo "  Project ID: $PROJECT_ID"
echo "  Region: $REGION"
echo "  Runtime: $RUNTIME"
echo "  Memory: $MEMORY"
echo "  Timeout: $TIMEOUT"
echo ""

# Set the active project
echo -e "${BLUE}Setting active project...${NC}"
gcloud config set project "$PROJECT_ID"
echo ""

# Deploy each function
FUNCTIONS=(
    "query_database"
    "insert_record"
    "update_record"
    "delete_record"
    "list_tables"
    "count_records"
    "health_check"
)

for FUNCTION_NAME in "${FUNCTIONS[@]}"; do
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}Deploying: ${FUNCTION_NAME}${NC}"
    echo -e "${BLUE}========================================${NC}"
    
    gcloud functions deploy "$FUNCTION_NAME" \
        --gen2 \
        --runtime="$RUNTIME" \
        --region="$REGION" \
        --source=. \
        --entry-point="$FUNCTION_NAME" \
        --trigger-http \
        --allow-unauthenticated \
        --memory="$MEMORY" \
        --timeout="$TIMEOUT" \
        --set-env-vars="SUPABASE_URL=$SUPABASE_URL,SUPABASE_KEY=$SUPABASE_KEY" \
        --quiet
    
    echo -e "${GREEN}✓ ${FUNCTION_NAME} deployed successfully${NC}"
    echo ""
done

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  ✓ All functions deployed!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Get function URLs
echo -e "${BLUE}Function URLs:${NC}"
echo ""

for FUNCTION_NAME in "${FUNCTIONS[@]}"; do
    FUNCTION_URL=$(gcloud functions describe "$FUNCTION_NAME" \
        --gen2 \
        --region="$REGION" \
        --format="value(serviceConfig.uri)" 2>/dev/null || echo "Error getting URL")
    
    echo -e "${GREEN}${FUNCTION_NAME}:${NC}"
    echo "  $FUNCTION_URL"
    echo ""
done

echo -e "${YELLOW}========================================${NC}"
echo -e "${YELLOW}  Next Steps:${NC}"
echo -e "${YELLOW}========================================${NC}"
echo "1. Copy the function URLs above"
echo "2. Update your .env file with GCF_ENDPOINT_BASE"
echo "3. Set USE_GCF=true in your .env"
echo "4. Restart your Chainlit app"
echo ""
echo -e "${GREEN}Deployment complete! 🚀${NC}"

