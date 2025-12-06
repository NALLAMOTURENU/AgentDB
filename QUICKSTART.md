# 🚀 Quick Start Guide - Serverless Multi-Agent System

## Prerequisites

1. **Google Cloud account** (free tier available)
2. **gcloud CLI installed** (`brew install google-cloud-sdk`)
3. **Supabase project** (for database)

## Setup (One-time)

### 1. Deploy Cloud Functions
```bash
cd gcf
export GCP_PROJECT_ID=your-project-id
export SUPABASE_URL=https://your-project.supabase.co
export SUPABASE_KEY=your-supabase-anon-key
./deploy.sh
```

Copy the function URLs from the output.

### 2. Configure Environment
Create `.env` file:
```bash
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
SUPABASE_URL=https://...
SUPABASE_KEY=...
GCF_ENDPOINT_BASE=https://us-central1-your-project.cloudfunctions.net
```

### 3. Install Dependencies
```bash
source .venv/bin/activate  # If using venv
pip install -r requirements.txt
```

## Running the App

```bash
chainlit run main.py -w
```

Or use the run script:
```bash
./run.sh
```

## What You'll See

1. Browser opens to http://localhost:8000
2. Welcome message explains the two agents
3. Start asking questions - the router will pick the right agent!

## Example Conversations

### Simple Queries → Felix 🐱 (Fast & Casual)
**You:** "What tables do you have?"  
**Felix:** "Alright, alright... let me check this contraption... *grumbles*"

**You:** "Show me all users"  
**Felix:** "Well butter my biscuit! I found 5 records in that there table!"

**You:** "Add a new user named John"  
**Felix:** "Listen here, chum, I've inserted your record. Now quit bothering me!"

### Complex Analysis → The Professor 🎓 (Thorough & Analytical)
**You:** "Analyze the user data and identify patterns"  
**Professor:** "After analyzing the database comprehensively, I've identified several notable patterns..."

**You:** "What's the optimal database structure for my needs?"  
**Professor:** "Let me provide a detailed assessment of your current schema and recommend improvements..."

**You:** "Explain the relationship between these tables"  
**Professor:** "I'll systematically examine the table relationships and their implications..."

## Tips

- 🎯 Be specific about table names and columns
- 🧪 Start with simple queries to meet Felix
- 📊 Try complex questions to see The Professor in action
- 🚦 The router automatically picks the right agent
- 🔍 Felix blames gremlins, Professor explains thoroughly
- 💾 Each browser session maintains its own conversation history
- ⚡ Felix is lightning-fast, Professor takes more time but gives better analysis

## Stopping the App

Press `Ctrl+C` in the terminal where Chainlit is running.

## Need Help?

Check the full README.md for detailed documentation!

