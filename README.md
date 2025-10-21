# AI Chat App with Ollama

A versatile AI chat application powered by Ollama, available both as a command-line interface and a modern web application with advanced export capabilities.

## 🚀 Features

- **Multiple Interfaces**: Command-line and web-based chat
- **AI Personalities**: General, Playful (Dumb-chan), and Intelligent (Smart-chan) modes
- **Chat Export**: Export conversations in text or JSON format to organized tmp folder
- **Real-time Web Interface**: Modern, responsive design with real-time messaging
- **File Downloads**: Direct download of chat history from web interface
- **Session Management**: Multiple chat sessions with independent histories
- **Unicode Support**: Robust handling of international characters

## Prerequisites

1. **Install Ollama**: Visit [https://ollama.ai](https://ollama.ai) to download and install Ollama for your operating system.

2. **Pull a model**: After installing Ollama, pull a model (e.g., llama2):
   ```bash
   ollama pull llama2
   ```

## Setup

1. **Create and activate virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Copy .env file**:
    ```
    cp .env.example .env
    ```

## Usage

### 🌐 Web Application (Recommended)

1. **Make sure Ollama is running**:
   ```bash
   ollama serve
   ```

2. **Start the web application**:
   ```bash
   # Basic usage (default: host=0.0.0.0, port=8080)
   python run.py --run web
   
   # Custom port
   python run.py --run web --port 5000
   
   # Alternative: Direct execution with custom shebang
   ./run.py --run web --port 8080
   ```

3. **Open your browser** and go to: `http://localhost:8080` (or your chosen port)

4. **Start chatting** with your AI assistant!

### 💻 Command Line Interface

1. **Make sure Ollama is running**:
   ```bash
   ollama serve
   ```

2. **Run the command-line chat app**:
   ```bash
   python run.py --run cli
   ```

## 🎭 AI Personalities

- **AI-chan (General)**: Friendly, helpful general assistant with kawaii anime personality
- **Dumb-chan (Playful)**: Silly, playful, and entertaining - acts like a fun-loving character
- **Smart-chan (Intelligent)**: Knowledgeable, detailed, and professional - like a Harvard student

Switch personalities using:
- **Web**: Use the dropdown menu in the header
- **CLI**: `/change <personality>` command (general, dumb, smart)

## 📝 Available Commands

### Web Interface Commands:
- `/help` - Show help message and available commands
- `/clear` - Clear conversation history
- `/change <type>` - Change AI personality (general, dumb, smart)
- `/export [filename]` - Download chat history
- `/new` - Start a new chat session

### CLI Commands:
- `/quit` or `/exit` - Exit the chat
- `/clear` - Clear conversation history
- `/help` - Show help message
- `/change <type>` - Change personality (general, dumb, smart)
- `/history [filename]` - Export chat history to tmp folder

## 📁 File Export System

All exported chat files are automatically saved to the `tmp/` folder:

### CLI Exports:
```bash
/history                    # Saves to tmp/chat_history_20231016_143052.json
/history my_chat           # Saves to tmp/my_chat.json
/history export.txt       # Saves to tmp/export.txt
```

### Web Exports:
- Files are generated in-memory for direct download
- No server-side storage for security
- Supports both text and JSON formats

## 🛠️ Configuration Options

### Command Line Arguments:
```bash
# Web application options
python run.py --run web --port 8080        # Custom port
python run.py --run web --port 5000        # Different port

# CLI application
python run.py --run cli                     # Command-line mode
```

## 🏗️ Project Structure

```
/home/jordy/dev/PY/dumbai/
├── app/
│   ├── cli.py           # Command-line interface
│   ├── web.py           # Flask web application
│   └── ollama.py        # Core AI chat functionality
├── templates/
│   └── index.html       # Web interface template
├── static/
│   └── styles.css       # Web interface styling
├── tmp/                 # Export files destination
├── .venv/              # Virtual environment
├── requirements.txt     # Python dependencies
├── run.py              # Main application launcher
└── README.md           # This file
```

## ✨ Features Overview

- ✅ Interactive chat with AI personalities
- ✅ Conversation history maintained during session
- ✅ Error handling for Ollama connection issues
- ✅ Model availability checking
- ✅ Unicode support with fallback handling
- ✅ File export system with organized storage
- ✅ Real-time web interface with SocketIO
- ✅ Session management and isolation
- ✅ Direct file downloads from web interface
- ✅ Virtual environment configuration
- ✅ Graceful shutdown with Ctrl+C

## 🔧 Customization

You can change the AI model by modifying the `model` parameter in the `OllamaChat` class initialization in `app/ollama.py`:

```python
bot = OllamaChat(model="your-preferred-model")
```

Available models depend on what you have pulled with Ollama. Common options include:
- `llama2` (default)
- `mistral`
- `codellama`
- `phi`
- `llama3`

## 🚨 Troubleshooting

### Connection Issues:
- **Error**: Connection refused to localhost:8080
  - **Solution**: Make sure you're using the virtual environment:
    ```bash
    source .venv/bin/activate
    python run.py --run web
    ```

### Ollama Issues:
- **Error**: Connection errors to Ollama
  - **Solution**: Make sure Ollama is running: `ollama serve`
- **Error**: Model not found
  - **Solution**: Pull the model first: `ollama pull llama2`
- **Check available models**: `ollama list`

### Package Issues:
- **Error**: ModuleNotFoundError
  - **Solution**: Activate virtual environment and install dependencies:
    ```bash
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

### Port Issues:
- **Error**: Port already in use
  - **Solution**: Use a different port: `python run.py --run web --port 8081`

## 📋 Requirements

- Python 3.8+
- Ollama installed and running
- Virtual environment (recommended)
- Modern web browser (for web interface)