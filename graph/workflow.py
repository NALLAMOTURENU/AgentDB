"""
LangGraph Workflow with Router Pattern
This module implements a multi-agent system with intelligent routing.
"""

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

# Import our custom components
from graph.state import AgentState
from graph.agent import router_node, felix_agent_node, professor_agent_node
from graph.tools import ALL_TOOLS


# ============================================================================
# WORKFLOW CONSTRUCTION WITH ROUTER PATTERN
# ============================================================================

# 1. Initialize the Graph with our State definition
workflow = StateGraph(AgentState)


# 2. Add the Nodes
# -----------------------------------------------------------------------------
# 'router' node: The Traffic Cop that decides which agent to use
workflow.add_node("router", router_node)

# 'felix' node: The grumpy 1920s cat (fast and casual)
workflow.add_node("felix", felix_agent_node)

# 'professor' node: The serious analytical expert (thorough and precise)
workflow.add_node("professor", professor_agent_node)

# 'tools' node: Executes the actual Supabase tool functions
# This is shared between both agents
workflow.add_node("tools", ToolNode(ALL_TOOLS))


# 3. Define the Entry Point
# -----------------------------------------------------------------------------
# When a new message comes in, check if agent is forced or route
def check_entry_point(state):
    """
    Check if user has forced an agent selection.
    If yes, skip router. If no, use router.
    """
    next_agent = state.get("next_agent")
    if next_agent and next_agent in ["felix", "professor"]:
        # User has forced an agent, skip router
        return next_agent
    # Use router for auto mode
    return "router"

workflow.set_conditional_entry_point(
    check_entry_point,
    {
        "router": "router",
        "felix": "felix",
        "professor": "professor"
    }
)


# 4. Define the Edges (The Flow)
# -----------------------------------------------------------------------------

# Router Decision: "router -> felix OR professor"
def route_to_agent(state):
    """
    Conditional edge function that routes based on the router's decision.
    """
    next_agent = state.get("next_agent", "felix")
    return next_agent

workflow.add_conditional_edges(
    "router",
    route_to_agent,
    {
        "felix": "felix",
        "professor": "professor"
    }
)

# Felix's conditional edge: "felix -> tools OR END"
# If Felix wants to use tools, go to tools node
# If Felix is done, go to END
workflow.add_conditional_edges(
    "felix",
    tools_condition,
)

# Professor's conditional edge: "professor -> tools OR END"
# If Professor wants to use tools, go to tools node
# If Professor is done, go to END
workflow.add_conditional_edges(
    "professor",
    tools_condition,
)

# After tools execute, route back based on which agent called them
def route_after_tools(state):
    """
    After tools run, send results back to the agent that called them.
    We check the last AI message to determine which agent made the tool call.
    """
    # Default to felix if we can't determine
    next_agent = state.get("next_agent", "felix")
    return next_agent

workflow.add_conditional_edges(
    "tools",
    route_after_tools,
    {
        "felix": "felix",
        "professor": "professor"
    }
)


# 5. Compile the Graph
# -----------------------------------------------------------------------------
# We use MemorySaver to keep track of conversation history in RAM
checkpointer = MemorySaver()
app = workflow.compile(checkpointer=checkpointer)


# ============================================================================
# EXPORT
# ============================================================================
# The compiled app is ready to be used in main.py
__all__ = ["app"]
