# 🤖 Agent Selection Feature

## Overview

The Multi-Agent Database System now includes a **model selector** that gives you full control over which AI agent handles your requests. You can choose between automatic routing or force a specific agent.

---

## 🎯 Available Modes

### 1. **🚦 Auto Mode** (Default)
- **How it works**: Smart router analyzes your request and picks the best agent
- **Best for**: General use, letting the system optimize for you
- **Routing logic**:
  - Simple queries (1-2 tool calls) → Felix (Claude)
  - Complex analysis (3+ tool calls) → Professor (Gemini)

### 2. **🐱 Force Felix (Claude Sonnet 4)**
- **How it works**: All requests go directly to Felix, bypassing the router
- **Best for**:
  - When you prefer Claude's response style
  - Fast, casual interactions
  - Vintage slang personality
  - Testing Claude-specific features
- **Model**: Claude Sonnet 4 (Anthropic)

### 3. **🎓 Force Professor (Gemini 1.5 Pro)**
- **How it works**: All requests go directly to The Professor, bypassing the router
- **Best for**:
  - When you prefer Gemini's analytical style
  - Thorough, detailed explanations
  - Professional tone
  - Testing Gemini-specific features
- **Model**: Gemini 1.5 Pro (Google)

---

## 🎮 How to Use

### Changing Agent Mode

1. **Click the Settings Icon (⚙️)** in the top-right corner of the chat interface
2. **Select your preferred mode** from the dropdown:
   - Auto (Let Router Decide)
   - Felix (Force Claude)
   - Professor (Force Gemini)
3. **Click outside** the settings panel to close it
4. You'll see a confirmation message showing the active mode

### Visual Indicators

Every response shows which agent handled it:

```
🐱 [Felix (Claude)]
Well butter my biscuit! I found 5 records...

🎓 [The Professor (Gemini)]
After analyzing the database, I've identified 5 records...

🚦 [Auto Mode - Router Deciding...]
(Shows while router is analyzing)
```

---

## 🔄 Mode Comparison

| Feature | Auto Mode | Force Felix | Force Professor |
|---------|-----------|-------------|-----------------|
| **Routing** | Smart router | Direct to Felix | Direct to Professor |
| **Speed** | Optimized | Fast | Moderate |
| **Personality** | Varies | Grumpy cat | Professional |
| **Best For** | General use | Quick queries | Deep analysis |
| **Model** | Both | Claude only | Gemini only |
| **Cost** | Optimized | Claude pricing | Gemini pricing |

---

## 💡 Use Cases

### When to Use Auto Mode
- ✅ You want the system to optimize for you
- ✅ Mixed workload (simple + complex queries)
- ✅ You don't have a model preference
- ✅ Cost optimization (router picks cheaper option when appropriate)

### When to Force Felix (Claude)
- ✅ You prefer Claude's response quality
- ✅ You want consistent personality (grumpy cat)
- ✅ Testing Claude-specific features
- ✅ You have Claude API credits to use
- ✅ Quick, casual interactions

### When to Force Professor (Gemini)
- ✅ You prefer Gemini's analytical style
- ✅ You want professional, detailed responses
- ✅ Testing Gemini-specific features
- ✅ You have Gemini API credits to use
- ✅ Complex analytical tasks

---

## 🔧 Technical Details

### How It Works

#### Auto Mode Flow:
```
User Message → Router (Claude Haiku) → Analyzes Complexity
                ↓
        Simple?     Complex?
           ↓            ↓
        Felix      Professor
```

#### Forced Mode Flow:
```
User Message → Skip Router → Go Directly to Selected Agent
                              ↓
                        Felix or Professor
```

### State Management

The agent mode is stored in the Chainlit session:
```python
cl.user_session.set("agent_mode", "auto")  # or "felix" or "professor"
```

When a forced mode is active, the workflow entry point changes:
```python
if agent_mode != "auto":
    inputs["next_agent"] = agent_mode  # Skip router
```

### Performance Impact

- **Auto Mode**: +1 LLM call (router) before agent
- **Forced Mode**: 0 extra calls, direct to agent
- **Latency**: Forced mode is ~200-500ms faster (no router delay)

---

## 📊 Analytics Integration

The conversation history tracks which agent handled each request:

```python
{
    "timestamp": "2025-12-05T10:30:45",
    "user": "Show me all users",
    "agent": "felix",  # or "professor"
    "response": "..."
}
```

Use the **📊 Summarize Chat** button to see:
- Agent usage breakdown (Felix vs Professor %)
- Which mode was most used
- Response patterns

---

## 🎨 UI Components

### Settings Panel
```
🤖 Agent Selection Mode
┌─────────────────────────┐
│ ▼ Auto                  │  ← Dropdown selector
├─────────────────────────┤
│   Auto                  │
│   Felix                 │
│   Professor             │
└─────────────────────────┘
Choose which agent handles your requests
```

### Mode Confirmation Messages
When you change modes, you'll see:

**Auto Mode:**
> 🚦 **Auto Mode Enabled**  
> The smart router will analyze your requests and choose the best agent.

**Felix Mode:**
> 🐱 **Felix Mode Enabled**  
> All requests will be handled by Felix (Claude Sonnet 4) - fast and casual!

**Professor Mode:**
> 🎓 **Professor Mode Enabled**  
> All requests will be handled by The Professor (Gemini 1.5 Pro) - thorough and analytical!

---

## 🔍 Troubleshooting

### Settings Not Appearing
- Refresh the browser page
- Check Chainlit version (requires 2.0+)
- Look for the ⚙️ icon in top-right corner

### Mode Not Changing
- Click outside the settings panel after selecting
- Check for confirmation message
- Try refreshing the page

### Wrong Agent Responding
- Verify the mode indicator in the response
- Check if you're in forced mode
- Clear history and try again

### Router Still Being Used
- Make sure you selected "Felix" or "Professor", not "Auto"
- Check the session settings with: `cl.user_session.get("agent_mode")`

---

## 🚀 Advanced Usage

### Switching Mid-Conversation

You can change modes at any time during a conversation:

```
[Auto Mode] User: "Show me all users"
            Felix: "Found 5 users..."

[Switch to Professor Mode]

[Professor Mode] User: "Analyze those users"
                 Professor: "Based on the 5 users we discussed..."
```

The conversation history is maintained across mode switches!

### Testing Both Models

Great for comparing Claude vs Gemini:

1. Ask a question in Felix mode
2. Switch to Professor mode
3. Ask the same question
4. Compare responses!

### Cost Optimization

- Use **Auto Mode** for mixed workloads (router optimizes)
- Use **Felix** when you know queries are simple (skip router cost)
- Use **Professor** when you know queries are complex (skip router cost)

---

## 📈 Future Enhancements

Potential additions:
- Model-specific settings (temperature, max tokens)
- Custom routing rules
- A/B testing mode (alternate between models)
- Performance metrics per model
- Cost tracking per model
- Save preferred mode as default

---

## 📚 Related Documentation

- [README.md](README.md) - Main project documentation
- [HISTORY_FEATURE.md](HISTORY_FEATURE.md) - Conversation history feature
- [QUICKSTART.md](QUICKSTART.md) - Getting started guide

---

**Enjoy full control over your AI agents!** 🎉

