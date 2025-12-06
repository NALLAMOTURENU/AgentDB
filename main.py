"""
Chainlit Frontend - The User Interface
This module provides the chat interface for interacting with Felix the Toon Database Cat.
"""

import chainlit as cl
import uuid
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from graph.workflow import app  # Import the compiled LangGraph workflow
from datetime import datetime


# ============================================================================
# CHAT SESSION START
# ============================================================================

@cl.on_chat_start
async def start():
    """
    Runs when a user opens the browser and starts a new chat session.
    Sets up a unique thread_id for conversation history tracking.
    """
    # Generate a unique ID for this conversation session
    # This allows the MemorySaver to keep track of this specific user's history
    thread_id = str(uuid.uuid4())
    cl.user_session.set("thread_id", thread_id)
    cl.user_session.set("conversation_history", [])
    cl.user_session.set("start_time", datetime.now())
    
    # Set default agent selection mode to "auto" (router decides)
    cl.user_session.set("agent_mode", "auto")
    
    # Send welcome message explaining the router system
    await cl.Message(
        content="**Welcome to the Multi-Agent Database System!** 🤖\n\n"
                "I have **two specialists** ready to help you:\n\n"
                "🐱 **Felix** (Claude Sonnet 4) - Fast & casual\n"
                "   • Quick queries and simple operations\n"
                "   • Speaks in vintage 1920s slang\n\n"
                "🎓 **The Professor** (Gemini 2.5 Flash) - Thorough & analytical\n"
                "   • Complex analysis and strategic decisions\n"
                "   • Detailed explanations\n\n"
                "🚦 **Agent Selection** - Choose how to route your requests:\n"
                "   • **Auto Mode** (Default): Smart router picks the best agent\n"
                "   • **Force Felix**: Always use Claude for all queries\n"
                "   • **Force Professor**: Always use Gemini for all queries\n\n"
                "💾 **History Feature** - Track conversations and get analytics\n\n"
                "**Use the settings icon (⚙️) above to change agent mode!**"
    ).send()
    
    # Add model selection settings
    settings = await cl.ChatSettings(
        [
            cl.input_widget.Select(
                id="agent_mode",
                label="🤖 Agent Selection Mode",
                values=["auto", "felix", "professor"],
                initial_value="auto",
                description="Choose which agent handles your requests"
            )
        ]
    ).send()
    
    # Add action buttons for history management
    actions = [
        cl.Action(name="view_history", payload={"action": "view"}, label="📜 View History", description="See conversation history"),
        cl.Action(name="summarize_history", payload={"action": "summarize"}, label="📊 Summarize Chat", description="Get conversation summary"),
        cl.Action(name="clear_history", payload={"action": "clear"}, label="🗑️ Clear History", description="Reset conversation")
    ]
    
    await cl.Message(
        content="**History Controls:**",
        actions=actions
    ).send()


# ============================================================================
# MESSAGE HANDLER
# ============================================================================

@cl.on_settings_update
async def settings_update(settings):
    """
    Handler for when user changes settings (agent mode selection)
    """
    agent_mode = settings.get("agent_mode", "auto")
    cl.user_session.set("agent_mode", agent_mode)
    
    mode_messages = {
        "auto": "🚦 **Auto Mode Enabled**\nThe smart router will analyze your requests and choose the best agent.",
        "felix": "🐱 **Felix Mode Enabled**\nAll requests will be handled by Felix (Claude Sonnet 4) - fast and casual!",
        "professor": "🎓 **Professor Mode Enabled**\nAll requests will be handled by The Professor (Gemini 2.5 Flash) - thorough and analytical!"
    }
    
    await cl.Message(content=mode_messages.get(agent_mode, "Settings updated!")).send()


@cl.on_message
async def main(message: cl.Message):
    """
    Runs every time the user sends a message.
    Processes the message through the LangGraph workflow and streams the response.
    
    Args:
        message: The incoming message from the user
    """
    # 1. Get the thread ID, history, and agent mode from the session
    thread_id = cl.user_session.get("thread_id")
    conversation_history = cl.user_session.get("conversation_history", [])
    agent_mode = cl.user_session.get("agent_mode", "auto")
    
    # 2. Prepare the input for LangGraph
    # Create a proper HumanMessage object
    inputs = {"messages": [HumanMessage(content=message.content)]}
    
    # If user has forced an agent, override the router decision
    if agent_mode != "auto":
        inputs["next_agent"] = agent_mode
    
    # 3. Set the config for the checkpointer
    # The thread_id allows MemorySaver to maintain conversation history
    config = {"configurable": {"thread_id": thread_id}}
    
    # 4. Show which mode is active and create placeholder message
    mode_indicator = ""
    if agent_mode == "felix":
        mode_indicator = "🐱 **[Felix Mode - Claude]**\n\n"
    elif agent_mode == "professor":
        mode_indicator = "🎓 **[Professor Mode - Gemini]**\n\n"
    elif agent_mode == "auto":
        mode_indicator = "🚦 **[Auto Mode - Router Deciding...]**\n\n"
    
    msg = cl.Message(content=mode_indicator)
    await msg.send()
    
    # Track which agent handled this
    agent_used = None
    final_response = None
    
    # 5. Stream the response from LangGraph
    # stream_mode="values" gives us the updated state after every node finishes
    try:
        async for event in app.astream(inputs, config=config, stream_mode="values"):
            
            # Get the latest list of messages from the state
            messages = event.get("messages")
            next_agent = event.get("next_agent")
            
            # Track which agent was selected
            if next_agent and not agent_used:
                agent_used = next_agent
            
            if messages:
                last_message = messages[-1]
                
                # We only want to show the AI's final text response
                # We ignore:
                # - ToolMessages (raw database results)
                # - UserMessages (echo of user input)
                # - AIMessages with only tool_calls but no content
                if hasattr(last_message, 'type') and last_message.type == "ai" and last_message.content:
                    # Ensure content is always a string to avoid JavaScript .trim() errors
                    content = last_message.content
                    
                    # Handle list content (Claude sometimes returns lists)
                    if isinstance(content, list):
                        # Extract text from list of content blocks
                        content = " ".join([str(item.get("text", item)) if isinstance(item, dict) else str(item) for item in content])
                    
                    # Ensure it's a string
                    final_response = str(content) if content else ""
                    
                    # Add agent indicator to response
                    agent_emoji = "🐱" if agent_used == "felix" else "🎓" if agent_used == "professor" else "🤖"
                    agent_name = "Felix (Claude)" if agent_used == "felix" else "The Professor (Gemini)" if agent_used == "professor" else "Unknown"
                    
                    msg.content = f"{agent_emoji} **[{agent_name}]**\n\n{final_response}"
                    await msg.update()
        
        # 6. Save to conversation history
        if final_response:
            history_entry = {
                "timestamp": datetime.now().isoformat(),
                "user": message.content,
                "agent": agent_used or "unknown",
                "response": final_response[:500] + "..." if len(final_response) > 500 else final_response
            }
            conversation_history.append(history_entry)
            cl.user_session.set("conversation_history", conversation_history)
    
    except Exception as e:
        # If something goes wrong, Felix blames the gremlins
        error_msg = (
            "**Felix:** 💢\n\n"
            "Aww, horsefeathers! The contraption broke down! "
            f"The gremlins in the wires say: `{str(e)}`\n\n"
            "Try again, and maybe it'll work this time... or maybe it won't. "
            "Who knows with these newfangled machines!"
        )
        msg.content = error_msg
        await msg.update()
        
        # Log error in history
        history_entry = {
            "timestamp": datetime.now().isoformat(),
            "user": message.content,
            "agent": "error",
            "response": f"Error: {str(e)}"
        }
        conversation_history.append(history_entry)
        cl.user_session.set("conversation_history", conversation_history)


# ============================================================================
# RUN INSTRUCTIONS
# ============================================================================
"""
To run this application:

1. Make sure your virtual environment is activated:
   source .venv/bin/activate

2. Ensure your .env file has the required keys:
   - OPENAI_API_KEY
   - SUPABASE_URL
   - SUPABASE_KEY

3. Run the Chainlit app:
   chainlit run main.py -w

4. Open your browser to the URL shown (usually http://localhost:8000)

5. Start chatting with Felix!

Example queries to try:
- "What tables do you have?"
- "Show me all records from the users table"
- "Add a new user named John with email john@example.com"
- "Count how many active users there are"
"""


# ============================================================================
# HISTORY ACTION HANDLERS
# ============================================================================

@cl.action_callback("view_history")
async def view_history(action: cl.Action):
    """
    Handler for viewing conversation history
    """
    conversation_history = cl.user_session.get("conversation_history", [])
    start_time = cl.user_session.get("start_time")
    
    if not conversation_history:
        await cl.Message(
            content="**📜 Conversation History**\n\nNo messages yet! Start chatting with Felix or The Professor."
        ).send()
        return
    
    # Build formatted history
    history_text = f"**📜 Conversation History**\n\n"
    history_text += f"**Session Started:** {start_time.strftime('%Y-%m-%d %H:%M:%S') if start_time else 'Unknown'}\n"
    history_text += f"**Total Exchanges:** {len(conversation_history)}\n\n"
    history_text += "---\n\n"
    
    for idx, entry in enumerate(conversation_history, 1):
        agent_emoji = "🐱" if entry["agent"] == "felix" else "🎓" if entry["agent"] == "professor" else "❓"
        timestamp = entry.get("timestamp", "Unknown")
        
        history_text += f"**#{idx}** - {timestamp}\n"
        history_text += f"{agent_emoji} **Agent:** {entry['agent'].title()}\n"
        history_text += f"**👤 You:** {entry['user']}\n"
        history_text += f"**🤖 Response:** {entry['response'][:200]}{'...' if len(entry['response']) > 200 else ''}\n\n"
        history_text += "---\n\n"
    
    await cl.Message(content=history_text).send()


@cl.action_callback("summarize_history")
async def summarize_history(action: cl.Action):
    """
    Handler for summarizing conversation history
    """
    conversation_history = cl.user_session.get("conversation_history", [])
    start_time = cl.user_session.get("start_time")
    
    if not conversation_history:
        await cl.Message(
            content="**📊 Conversation Summary**\n\nNo messages to summarize yet!"
        ).send()
        return
    
    # Calculate statistics
    total_messages = len(conversation_history)
    felix_count = sum(1 for e in conversation_history if e["agent"] == "felix")
    professor_count = sum(1 for e in conversation_history if e["agent"] == "professor")
    error_count = sum(1 for e in conversation_history if e["agent"] == "error")
    
    # Calculate session duration
    duration = datetime.now() - start_time if start_time else None
    duration_str = str(duration).split('.')[0] if duration else "Unknown"
    
    # Extract topics (first few words of user queries)
    topics = [entry["user"][:50] + "..." if len(entry["user"]) > 50 else entry["user"] 
              for entry in conversation_history[:5]]
    
    summary = f"""**📊 Conversation Summary**

**Session Information:**
- Started: {start_time.strftime('%Y-%m-%d %H:%M:%S') if start_time else 'Unknown'}
- Duration: {duration_str}
- Total Exchanges: {total_messages}

**Agent Usage:**
- 🐱 Felix: {felix_count} messages ({felix_count/total_messages*100:.1f}%)
- 🎓 Professor: {professor_count} messages ({professor_count/total_messages*100:.1f}%)
- ❌ Errors: {error_count}

**Recent Topics Discussed:**
"""
    
    for idx, topic in enumerate(topics, 1):
        summary += f"{idx}. {topic}\n"
    
    summary += f"\n**Average Response Rate:** {total_messages / (duration.total_seconds() / 60):.2f} messages/minute" if duration else ""
    
    await cl.Message(content=summary).send()


@cl.action_callback("clear_history")
async def clear_history(action: cl.Action):
    """
    Handler for clearing conversation history
    """
    # Clear the session history
    cl.user_session.set("conversation_history", [])
    cl.user_session.set("start_time", datetime.now())
    
    # Generate new thread_id for fresh LangGraph memory
    new_thread_id = str(uuid.uuid4())
    cl.user_session.set("thread_id", new_thread_id)
    
    await cl.Message(
        content="**🗑️ History Cleared**\n\nConversation history has been reset. Starting fresh with a new session!"
    ).send()

