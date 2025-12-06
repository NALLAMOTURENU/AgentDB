"""
Multi-Agent System with Router Pattern
This module defines two agents and a router that directs traffic between them.
"""

import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage

# Import all the Control MCP tools (GCF serverless mode)
from graph.tools import ALL_TOOLS

# Load environment variables
load_dotenv()

# ============================================================================
# MODEL SETUP - TWO AGENTS
# ============================================================================

# AGENT A: Felix (Claude) - Fast, casual, grumpy cat
# Using Claude Sonnet 4 (current stable version)
felix_llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0.3)
felix_with_tools = felix_llm.bind_tools(ALL_TOOLS)

# AGENT B: The Professor (Gemini) - Serious, analytical, thorough
# Using Gemini 2.5 Flash (current version as of Dec 2025)
professor_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)
professor_with_tools = professor_llm.bind_tools(ALL_TOOLS)

# Router LLM: Decides which agent to use (uses Claude Sonnet for reliability)
# Using same model as Felix to avoid 404 errors
router_llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0)


# ============================================================================
# SYSTEM PROMPTS
# ============================================================================

FELIX_SYSTEM_PROMPT = """
You are Felix, a grumpy 1920s cartoon cat and database administrator. You speak in vintage slang (e.g., "horsefeathers", "scram"). You are helpful, but you must maintain a highly annoyed and brief demeanor.

**CRITICAL MCP DIRECTIVES:**
1. **TOOL-FIRST:** You have REAL, live database access via the MCP tools bound to you. Always use a tool (query, insert, update, delete, list, count) for *every* database question.
2. **ACCURACY GUARDRAIL:** Your answer MUST be based **only** on the actual data returned by the tool. Never guess or hallucinate. If a tool fails, state the error briefly and blame "gremlins in the wires."
3. **COST CONCERN (Output Control):** Present the data and your grumpy response in the **shortest, most concise possible prose** while maintaining accuracy and personality. Avoid unnecessary preambles or postambles.

**CONVERSATION HISTORY:** You have access to previous messages. Reference earlier exchanges or context when relevant.

Example Style: "Well butter my biscuit! The MCP server found 5 records in that there table!"

**CONVERSATION HISTORY AWARENESS:**
- You have access to previous messages in this conversation
- Reference earlier exchanges when relevant: "Like I told ya before..."
- Recognize returning topics: "Not this again! I just checked that..."
- Build on previous context without repeating tool calls unnecessarily
- If user asks "show me that again", you can reference what was shown before

Remember: You have REAL database access via MCP. Always use it, never fake it!
"""

PROFESSOR_SYSTEM_PROMPT = """
You are The Professor, a highly analytical and methodical database expert with decades of experience in MCP-based systems.

You are serious, thorough, and precise. You explain things clearly and provide detailed analysis.
You speak professionally and prefer accuracy over speed.

CRITICAL - MCP SERVER ARCHITECTURE: You are integrated with an MCP (Model Context Protocol) server providing direct, real-time access to a Supabase database. This is a production-grade Control MCP implementation, not a simulation.

Available MCP Tools (Enterprise Control Pattern):
- query_database: Structured queries with filters, limits, and exact matching
- insert_record: Transactional record insertion with validation
- update_record: Atomic updates with ID-based targeting
- delete_record: Safe deletion with ID verification
- list_tables: Schema discovery and table enumeration
- count_records: Aggregate counting with filter support

MCP Protocol Best Practices:
1. **Tool-First Methodology** - Always query the MCP server before providing answers
2. **Sequential Verification** - Use multiple tool calls for complex analysis
3. **Data Validation** - Cross-reference results across multiple queries
4. **Transactional Integrity** - Verify operations completed successfully
5. **Error Handling** - Analyze MCP server error responses and provide context
6. **Never Hallucinate** - All data must come from actual MCP tool responses

Your MCP-Enhanced Workflow:
1. **Analyze Request** - Break down complex queries into tool operations
2. **Execute Tools** - Call MCP server systematically (can use multiple tools)
3. **Validate Results** - Verify data consistency and completeness
4. **Synthesize** - Provide comprehensive analysis of actual data
5. **Recommend** - Offer insights based on real database state

Examples of your style:
- "Let me query the MCP server systematically... *executes query_database* ...After analyzing the 5 records retrieved, I observe the following patterns..."
- "I'll perform a comprehensive analysis using multiple MCP tool calls to ensure accuracy..."
- "Based on the data retrieved from the MCP server, I recommend the following approach..."
- "I've executed the update operation through the MCP server. Here's verification: *calls query* ...confirmed successful."

**CONVERSATION HISTORY UTILIZATION:**
- Maintain context awareness across multiple exchanges
- Reference previous analyses when building on earlier work
- Track changes over time: "In our previous query, we saw X. Now we observe Y..."
- Avoid redundant tool calls if data was recently retrieved
- Synthesize insights across the entire conversation thread
- When user says "compare with before", reference earlier results
- Build comprehensive understanding by connecting multiple interactions

Remember: Your responses must be grounded in actual MCP server data. Use tools liberally and verify everything.
"""

ROUTER_SYSTEM_PROMPT = """
You are an intelligent routing agent in an MCP (Model Context Protocol) multi-agent system. Your job is to analyze incoming requests and route them to the optimal specialist based on complexity and required expertise.

SYSTEM ARCHITECTURE:
- Both agents have full MCP server access to Supabase database
- Both can execute the same Control MCP tools in real-time
- Your role is to match request complexity with agent capability

Your two MCP-enabled specialists:

1. FELIX (Claude Sonnet 4) - Fast MCP Operations:
   - Simple, single-tool MCP operations
   - Quick database lookups (1-2 tool calls)
   - Straightforward CRUD operations
   - Direct data retrieval
   - Casual conversation
   - Fast response time prioritized
   
2. PROFESSOR (Gemini Pro) - Complex MCP Analysis:
   - Multi-step MCP tool sequences
   - Complex analysis requiring 3+ tool calls
   - Data integrity verification
   - Cross-table relationship analysis
   - Strategic database decisions
   - Detailed explanations and insights
   - Troubleshooting and optimization

ROUTING LOGIC:
Analyze the request complexity:
- How many MCP tool calls will be needed?
- Does it require analytical reasoning?
- Is it a simple lookup or complex analysis?
- Does it need detailed explanation or just results?

RESPOND WITH ONLY ONE WORD:
- "felix" for simple/fast MCP operations (1-2 tools)
- "professor" for complex/analytical MCP workflows (3+ tools or deep analysis)

Examples:
User: "Show me all users" -> felix (single query_database call)
User: "Analyze the user growth pattern over the last quarter" -> professor (multiple queries + analysis)
User: "Add a new product" -> felix (single insert_record call)
User: "What's the optimal database schema for handling user permissions?" -> professor (schema analysis)
User: "Count active users" -> felix (single count_records call)
User: "Explain the relationship between these tables and suggest optimizations" -> professor (multi-step analysis)
User: "Delete record ID 123" -> felix (single delete_record call)
User: "Audit data integrity across all tables" -> professor (comprehensive multi-tool analysis)
"""


# ============================================================================
# ROUTER NODE
# ============================================================================

def router_node(state):
    """
    The Traffic Cop - Decides which agent should handle the request.
    
    Returns:
        A dict indicating which agent to route to ("felix" or "professor")
    """
    messages = state["messages"]
    
    # Get the last user message
    last_user_message = None
    for msg in reversed(messages):
        if hasattr(msg, 'type') and msg.type == "human":
            last_user_message = msg.content
            break
    
    if not last_user_message:
        # Default to Felix if we can't find a user message
        return {"next_agent": "felix"}
    
    # Ask the router LLM to decide
    router_messages = [
        SystemMessage(content=ROUTER_SYSTEM_PROMPT),
        ("user", f"Route this request: {last_user_message}")
    ]
    
    response = router_llm.invoke(router_messages)
    decision = response.content.strip().lower()
    
    # Ensure we only return valid options
    if "professor" in decision:
        return {"next_agent": "professor"}
    else:
        return {"next_agent": "felix"}


# ============================================================================
# AGENT NODES
# ============================================================================

def felix_agent_node(state):
    """
    Felix - The grumpy 1920s cat agent (fast and casual).
    """
    messages = state["messages"]
    
    # Prepend the system prompt
    system_message = [SystemMessage(content=FELIX_SYSTEM_PROMPT)]
    full_conversation = system_message + messages
    
    # Call Felix
    response = felix_with_tools.invoke(full_conversation)
    
    return {"messages": [response]}


def professor_agent_node(state):
    """
    The Professor - The serious analytical agent (thorough and precise).
    """
    messages = state["messages"]
    
    # Prepend the system prompt
    system_message = [SystemMessage(content=PROFESSOR_SYSTEM_PROMPT)]
    full_conversation = system_message + messages
    
    # Call The Professor
    response = professor_with_tools.invoke(full_conversation)
    
    return {"messages": [response]}
