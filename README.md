# 🤖 Multi-Agent Database System - Control MCP with Router Pattern

A sophisticated LangGraph system with **two specialized agents** and an intelligent **router** that automatically directs your requests to the right expert. All agents have **direct real-time access** to your Supabase database through a configured **MCP (Model Context Protocol) server** connected to Claude API.

## 🎯 What is This?

This is an advanced **Control MCP** implementation with the **Router Pattern**:
- **🚦 Smart Router** - Analyzes your request and routes to the best agent
- **🐱 Felix** (Claude Sonnet 4) - Fast, casual agent for simple queries via MCP
- **🎓 The Professor** (Gemini 2.5 Flash) - Thorough, analytical agent for complex MCP workflows
- **🛠️ MCP Server** - Real-time Supabase database access through Model Context Protocol
- **🔄 LangGraph** - Orchestrates the multi-agent workflow
- **💬 Chainlit** - Beautiful chat interface with history tracking
- **⚡ Live Data** - All responses use ACTUAL database data via MCP, never simulated
- **📜 History Feature** - Track conversations, view analytics, and enable context-aware responses
- **🎛️ Agent Selector** - Choose between Auto routing, Force Felix (Claude), or Force Professor (Gemini)

## 📁 Project Structure

```
my_project/
├── graph/
│   ├── __init__.py       # Package exports
│   ├── state.py          # AgentState with routing info
│   ├── tools.py          # GCF-based tools (serverless)
│   ├── agent.py          # Router + Felix + Professor agents
│   └── workflow.py       # Router pattern orchestration
├── gcf/                  # Google Cloud Functions
│   ├── main.py           # Cloud Function endpoints
│   ├── requirements.txt  # GCF dependencies
│   ├── deploy.sh         # Deployment script
│   └── README.md         # GCF quick start
├── main.py               # Chainlit frontend
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables (create this!)
└── .env.example          # Template for .env file
```

## 🚀 Setup Instructions

### 1. Deploy Cloud Functions

```bash
cd gcf
export GCP_PROJECT_ID=your-project-id
./deploy.sh
```

Copy the function URLs from the output.

### 2. Configure Environment

Create `.env` file with your credentials:

```bash
# API Keys
ANTHROPIC_API_KEY=sk-ant-...    # From console.anthropic.com
GOOGLE_API_KEY=...              # From aistudio.google.com

# Supabase (used by Cloud Functions)
SUPABASE_URL=https://...
SUPABASE_KEY=...

# Cloud Functions (from deploy.sh output)
GCF_ENDPOINT_BASE=https://us-central1-your-project.cloudfunctions.net
```

See [ENV_SETUP.md](ENV_SETUP.md) for detailed instructions.

### 3. Install Dependencies

```bash
source .venv/bin/activate  # If using venv
```

```bash
pip install -r requirements.txt
```

### 4. Start the Application

```bash
chainlit run main.py -w
```

The `-w` flag enables auto-reload when you make code changes.

### 5. Open Your Browser

Navigate to: http://localhost:8000

You should see Felix's welcome message!

## 📜 Conversation History

The system now includes a **comprehensive history feature**:

- **📜 View History** - See all past exchanges with timestamps and agent info
- **📊 Summarize Chat** - Get session statistics and analytics
- **🗑️ Clear History** - Start fresh with a new conversation
- **🧠 Context Awareness** - Agents remember previous exchanges and build on them

Agents can now reference earlier conversations:
- "Like I told ya before..." (Felix)
- "Based on our previous analysis..." (Professor)
- Avoid redundant database queries for recently retrieved data
- Build complex multi-turn workflows with full context

See [HISTORY_FEATURE.md](HISTORY_FEATURE.md) for complete documentation.

## 🎛️ Agent Selection

**NEW:** You now have full control over which AI model handles your requests!

Click the **⚙️ Settings** icon to choose:
- **🚦 Auto Mode** (Default) - Smart router picks the best agent
- **🐱 Force Felix** - Always use Claude Sonnet 4 (fast & casual)
- **🎓 Force Professor** - Always use Gemini 2.5 Flash (thorough & analytical)

Each response shows which agent handled it with visual indicators.

See [AGENT_SELECTOR.md](AGENT_SELECTOR.md) for complete documentation.

## ☁️ Serverless Architecture

**All database tools run as Google Cloud Functions** for infinite scalability!

- **100% Serverless** - No database connections in your main app
- **Auto-Scaling** - Handles unlimited concurrent users
- **Cost-Effective** - Pay only for what you use (often $0-2/month)
- **Production Ready** - Battle-tested infrastructure

**Setup**: See [GCF_DEPLOYMENT.md](GCF_DEPLOYMENT.md) for complete guide

```bash
# Deploy to Google Cloud
cd gcf
./deploy.sh

# Configure in .env
GCF_ENDPOINT_BASE=https://your-function-url
```

## 🎮 Using the System

The system automatically routes your requests to the right agent. Here are some examples:

### Simple Queries (Felix 🐱)
- "What tables do you have?"
- "Show me all users"
- "Add a new user named Alice"
- "How many records are in the orders table?"
- "Delete user with id 789"

**Felix will respond in vintage 1920s slang!**

### Complex Analysis (The Professor 🎓)
- "Analyze the user growth pattern over the last quarter"
- "What's the relationship between these tables?"
- "Can you explain the data structure and suggest optimizations?"
- "Perform a comprehensive audit of the database integrity"
- "Compare and contrast the different data segments"

**The Professor will provide detailed, analytical responses!**

### Mixed Operations
The router is smart - it understands context:
- "Show me all users" → Felix (simple)
- "Show me all users and analyze their behavior patterns" → Professor (complex)

## 🛠️ MCP Server Tools (Control Pattern)

Both Felix and The Professor have access to 6 real-time MCP tools connected to your Supabase instance:

1. **query_database** - Execute live queries with filters and limits
2. **insert_record** - Insert records directly into Supabase tables
3. **update_record** - Atomically modify existing records by ID
4. **delete_record** - Permanently remove records from database
5. **list_tables** - Discover available tables in your schema
6. **count_records** - Get accurate record counts with optional filters

**MCP Architecture Benefits:**
- ✅ Real-time database access (not simulated)
- ✅ Direct Supabase integration via MCP protocol
- ✅ Transactional safety and error handling
- ✅ Standardized tool interface following MCP spec
- ✅ Agents receive actual data, never hallucinate results

## 🎭 Agent Personalities

### 🐱 Felix (Claude 3.5 Sonnet)
- Grumpy 1920s cartoon cat
- Speaks in vintage slang ("the bee's knees", "horsefeathers", "scram")
- Fast and casual responses
- Blames "gremlins in the wires" when things go wrong
- Perfect for quick database operations

### 🎓 The Professor (Gemini 1.5 Pro)
- Serious analytical expert
- Professional and thorough
- Provides detailed explanations
- Methodical approach to complex problems
- Perfect for strategic decisions and analysis

### 🚦 Router (Claude 3 Haiku)
- Lightning-fast decision making
- Analyzes request complexity
- Routes to the best specialist
- Invisible to the user

## 🔧 Customization

### Change the LLM Models

Edit `graph/agent.py` to customize each agent:

```python
# Felix (Claude models):
felix_llm = ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=0.7)  # Current - most capable
felix_llm = ChatAnthropic(model="claude-3-5-haiku-20241022", temperature=0.7)   # Faster, cheaper
felix_llm = ChatAnthropic(model="claude-3-opus-20240229", temperature=0.7)      # Most powerful

# Professor (Gemini models):
professor_llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0.3)     # Current
professor_llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.3)   # Faster
professor_llm = ChatGoogleGenerativeAI(model="gemini-exp-1206", temperature=0.3)    # Experimental

# Router (Claude models):
router_llm = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)  # Current - fast & cheap
router_llm = ChatAnthropic(model="claude-3-5-haiku-20241022", temperature=0)  # Latest Haiku
```

### Modify Felix's Personality

Edit the `TOON_SYSTEM_PROMPT` in `graph/agent.py` to change how Felix behaves.

### Add More Tools

Add new tools to `graph/tools.py` and include them in the `ALL_TOOLS` list.

### Persistent Memory

To save conversation history across restarts, swap `MemorySaver` for `PostgresSaver` in `graph/workflow.py` (requires additional setup).

## 📚 Architecture

This project implements the **Router Pattern** with **Control MCP**:

```
User sends message
      ↓
   Router 🚦 (analyzes request)
      ↓
   Decides: Simple or Complex?
      ↓
   ├─→ Felix 🐱 (Groq) ────→ Tools 🛠️ ─→ Supabase 💾
   │      ↑___________________|
   │
   └─→ Professor 🎓 (Gemini) ─→ Tools 🛠️ ─→ Supabase 💾
          ↑___________________|
```

**Flow:**
1. User sends message via Chainlit
2. Router analyzes the request complexity
3. Routes to Felix (simple/fast) or Professor (complex/thorough)
4. Chosen agent processes request, may call tools
5. Tools interact directly with Supabase
6. Agent formats response with personality
7. User sees the response

## 🐛 Troubleshooting

### "Missing Supabase credentials" error
Make sure your `.env` file exists and has valid `SUPABASE_URL` and `SUPABASE_KEY`.

### "Anthropic API key not found" error
Make sure your `.env` file has a valid `ANTHROPIC_API_KEY` for Claude.

### "Google API key not found" error
Make sure your `.env` file has a valid `GOOGLE_API_KEY` for Gemini.

### Felix can't see my tables
Check that your Supabase key has the right permissions. Try using the `list_tables` tool first.

### Import errors
Make sure you've activated the virtual environment:
```bash
source .venv/bin/activate
```

## 📝 License

MIT License - Feel free to use and modify!

## 🎉 Credits

Built with:
- [LangGraph](https://github.com/langchain-ai/langgraph) - Multi-agent orchestration
- [LangChain](https://github.com/langchain-ai/langchain) - LLM framework
- [Chainlit](https://github.com/Chainlit/chainlit) - Chat interface
- [Supabase](https://supabase.com/) - Database
- [Anthropic Claude](https://www.anthropic.com/) - Powerful AI (Felix & Router)
- [Google Gemini](https://ai.google.dev/) - Advanced reasoning (Professor)

---

**Remember:** 
- Felix is grumpy but fast! 🐱⚡
- The Professor is thorough but slower! 🎓📊
- The Router picks the right one for you! 🚦✨

