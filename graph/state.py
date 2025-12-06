"""
Graph State Definition
This module defines the "shared memory" that flows through the LangGraph workflow.
"""

import operator
from typing import Annotated, TypedDict, List, Optional
from langchain_core.messages import BaseMessage


# ============================================================================
# AGENT STATE - The "Shared Memory" of the Graph
# ============================================================================

class AgentState(TypedDict):
    """
    The state object that gets passed between nodes in the LangGraph workflow.
    
    Attributes:
        messages: A list of messages in the conversation history.
                  Using Annotated with operator.add tells LangGraph to APPEND
                  new messages to the list rather than overwriting it.
        next_agent: Which agent the router has decided to use ("felix" or "professor").
                    This is set by the router node and used for conditional routing.
    """
    # The 'operator.add' reducer means: "When a node returns new messages,
    # append them to the existing list instead of replacing the whole list."
    messages: Annotated[List[BaseMessage], operator.add]
    
    # Router decision: which agent should handle this request
    next_agent: Optional[str]
