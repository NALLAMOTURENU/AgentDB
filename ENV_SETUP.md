# Environment Configuration

## Required Variables

Create a `.env` file in the project root with the following:

```bash
# ============================================================================
# LLM API Keys
# ============================================================================

# Anthropic Claude API Key (for Felix and Router)
# Get from: https://console.anthropic.com/settings/keys
ANTHROPIC_API_KEY=sk-ant-api03-your-actual-key-here

# Google Gemini API Key (for The Professor)  
# Get from: https://aistudio.google.com/app/apikey
GOOGLE_API_KEY=your-actual-google-key-here


# ============================================================================
# Supabase Database (for Cloud Functions)
# ============================================================================

# Supabase Project URL
# Get from: https://app.supabase.com/project/_/settings/api
SUPABASE_URL=https://your-project.supabase.co

# Supabase Anon/Public Key
# Get from: https://app.supabase.com/project/_/settings/api
SUPABASE_KEY=your-actual-supabase-key


# ============================================================================
# Google Cloud Functions (Required)
# ============================================================================

# Base URL for your deployed Cloud Functions
# Get this after running: cd gcf && ./deploy.sh
# Example: https://us-central1-your-project.cloudfunctions.net
GCF_ENDPOINT_BASE=https://us-central1-your-project.cloudfunctions.net


# ============================================================================
# Google Cloud Project (for deployment only)
# ============================================================================

# Your GCP Project ID (needed for deployment)
GCP_PROJECT_ID=your-gcp-project-id

# Deployment region (optional, defaults to us-central1)
GCP_REGION=us-central1
```

## Setup Steps

### 1. Copy Template
```bash
cp ENV_SETUP.md .env
# Edit .env with your actual values
```

### 2. Get API Keys

#### Anthropic (Claude)
1. Go to https://console.anthropic.com/settings/keys
2. Create a new API key
3. Copy to `ANTHROPIC_API_KEY`

#### Google (Gemini)
1. Go to https://aistudio.google.com/app/apikey
2. Create a new API key
3. Copy to `GOOGLE_API_KEY`

#### Supabase
1. Go to https://app.supabase.com
2. Select your project
3. Go to Settings → API
4. Copy `URL` to `SUPABASE_URL`
5. Copy `anon` key to `SUPABASE_KEY`

### 3. Deploy Cloud Functions

```bash
cd gcf
export GCP_PROJECT_ID=your-project-id
./deploy.sh
```

The script will output function URLs. Copy the base URL to `GCF_ENDPOINT_BASE`.

### 4. Start Application

```bash
chainlit run main.py -w
```

## Verification

Check that all variables are set:

```bash
# Should return your values (not empty)
grep -E "ANTHROPIC_API_KEY|GOOGLE_API_KEY|SUPABASE_URL|GCF_ENDPOINT_BASE" .env
```

## Troubleshooting

### "GCF_ENDPOINT_BASE is not set"
- You need to deploy Cloud Functions first
- Run `cd gcf && ./deploy.sh`
- Copy the base URL from deployment output

### "Anthropic API key not found"
- Check that your .env file exists
- Verify `ANTHROPIC_API_KEY=sk-ant-...` (starts with sk-ant-)

### "Google API key not found"
- Check that your .env file exists
- Verify `GOOGLE_API_KEY` is set

### "Supabase credentials missing"
- Both `SUPABASE_URL` and `SUPABASE_KEY` must be set
- These are used by Cloud Functions, not your main app

## Security Notes

- ⚠️ **Never commit .env to git** (already in .gitignore)
- ⚠️ Keep API keys secret
- ✅ Cloud Functions use environment variables securely
- ✅ All communication is over HTTPS

## Production Setup

For production, use Google Cloud Secret Manager:

```bash
# Store secrets securely
gcloud secrets create anthropic-key --data-file=- <<< "$ANTHROPIC_API_KEY"
gcloud secrets create google-key --data-file=- <<< "$GOOGLE_API_KEY"
gcloud secrets create supabase-url --data-file=- <<< "$SUPABASE_URL"
gcloud secrets create supabase-key --data-file=- <<< "$SUPABASE_KEY"

# Deploy with secrets
gcloud functions deploy query_database \
  --set-secrets="ANTHROPIC_API_KEY=anthropic-key:latest,..."
```

See [GCF_DEPLOYMENT.md](GCF_DEPLOYMENT.md) for more details.

