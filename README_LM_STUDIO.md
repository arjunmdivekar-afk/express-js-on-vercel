# Max Level AI Assistant for LM Studio

A beautiful, minimal CLI interface for interacting with LM Studio's local AI models using the Rich library.

## Features

- 🎨 **Beautiful Minimal UI** - Clean, colorful interface inspired by modern CLI tools
- 💬 **Full Chat Support** - Maintains conversation history with context
- ⚡ **Rich Commands** - Slash commands for easy control (`/help`, `/clear`, `/model`, etc.)
- 📊 **Statistics** - Track your conversation metrics
- 💾 **Export Chats** - Save conversations to JSON files
- 🎯 **Model Selection** - Switch between available LM Studio models
- ⚙️ **System Prompts** - Customize AI behavior with custom system prompts
- 📝 **Markdown Rendering** - Beautiful formatting for AI responses

## Requirements

- Python 3.8+
- LM Studio running locally with server enabled on port 1234
- Required packages: `rich`, `requests`

## Installation

```bash
pip install rich requests
```

## Usage

1. **Start LM Studio:**
   - Open LM Studio
   - Load a model
   - Enable the local server (usually on port 1234)

2. **Run the assistant:**
   ```bash
   python lm_studio_assistant.py
   ```

## Available Commands

| Command | Description |
|---------|-------------|
| `/help` | Show all available commands |
| `/clear` | Clear chat history |
| `/model` | List and select available models |
| `/model <name>` | Switch to a specific model |
| `/system` | View current system prompt |
| `/system <prompt>` | Set a new system prompt |
| `/stats` | Show conversation statistics |
| `/history` | Display chat history |
| `/export [file]` | Export chat to JSON (default: chat_export.json) |
| `/quit` or `/exit` | Exit the application |

## Configuration

You can modify these constants at the top of the file:

```python
LM_STUDIO_API_URL = "http://localhost:1234/v1"  # LM Studio server URL
DEFAULT_MODEL = "local-model"  # Default model name
```

## Color Scheme

- 🟢 **Green** - User messages
- 🔵 **Blue** - AI responses
- 🟡 **Yellow** - System messages
- 🔴 **Red** - Errors
- 🟣 **Magenta** - Commands
- 🔷 **Cyan** - Headers and titles

## Example Session

```
╔═══════════════════════════════════════════════════════════╗
║ 🤖 MAX LEVEL AI ASSISTANT | Model: llama-3-8b            ║
╚═══════════════════════════════════════════════════════════╝

You: Hello! Can you help me with Python?

╭───────────────────────────────────────────────────────────╮
│ AI Assistant                                              │
│                                                           │
│ Of course! I'd be happy to help you with Python. What    │
│ would you like to learn or work on?                       │
╰───────────────────────────────────────────────────────────╯
```

## Troubleshooting

**Cannot connect to LM Studio:**
- Make sure LM Studio is running
- Ensure the local server is enabled
- Check that it's listening on port 1234

**No models available:**
- Load a model in LM Studio first
- Use `/model` command to refresh the model list

## License

MIT License - Feel free to modify and distribute!
