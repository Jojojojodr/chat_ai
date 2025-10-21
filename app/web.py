from flask import Flask, render_template, request, jsonify, session, send_file, Response
from flask_socketio import SocketIO, emit
import uuid
import os
import json
from datetime import datetime
from io import StringIO
import app.ollama as ollama
from dotenv import load_dotenv

load_dotenv()

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__, 
           template_folder=os.path.join(project_root, 'templates'),
           static_folder=os.path.join(project_root, 'static'))
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')
socketio = SocketIO(app, cors_allowed_origins="*")

chat_sessions = {}

def generate_text_export(conversation_history, filename=None):
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"chat_history_{timestamp}.txt"
    elif not filename.endswith('.txt'):
        filename += '.txt'
    
    content = StringIO()
    content.write("=" * 60 + "\n")
    content.write("AI Chat App - Chat History Export\n")
    content.write(f"Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    content.write("=" * 60 + "\n\n")
    
    if not conversation_history:
        content.write("No conversation history available.\n")
        return content.getvalue(), filename
    
    for i, message in enumerate(conversation_history):
        role = message["role"]
        message_content = message["content"]
        
        if role == "system":
            content.write(f"[SYSTEM PROMPT]\n{message_content}\n\n")
            content.write("-" * 40 + "\n\n")
        elif role == "user":
            content.write(f"You: {message_content}\n\n")
        elif role == "assistant":
            content.write(f"AI: {message_content}\n\n")
            if i < len(conversation_history) - 1:
                content.write("-" * 20 + "\n\n")
    
    content.write("\n" + "=" * 60 + "\n")
    content.write("End of Chat History\n")
    content.write("=" * 60 + "\n")
    
    return content.getvalue(), filename

def generate_json_export(conversation_history, filename=None):
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"chat_history_{timestamp}.json"
    elif not filename.endswith('.json'):
        filename += '.json'
    
    export_data = {
        "export_info": {
            "exported_on": datetime.now().isoformat(),
            "total_messages": len(conversation_history)
        },
        "conversation": conversation_history
    }
    
    content = json.dumps(export_data, indent=2, ensure_ascii=False)
    return content, filename

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat_api():
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        session_id = data.get('session_id')
        
        if not message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        if session_id not in chat_sessions:
            chat_sessions[session_id] = ollama.OllamaChat()
        
        bot = chat_sessions[session_id]
        
        if message.startswith('/'):
            if message.lower().startswith('/export'):
                parts = message.split(maxsplit=1)
                filename = parts[1] if len(parts) > 1 else None
                format_type = 'text' if filename and filename.endswith('.txt') else 'json'
                
                try:
                    if format_type == 'json':
                        content, final_filename = generate_json_export(bot.conversation_history, filename)
                        mimetype = 'application/json'
                    else:
                        content, final_filename = generate_text_export(bot.conversation_history, filename)
                        mimetype = 'text/plain'
                    
                    content_size = len(content.encode('utf-8'))
                    if content_size < 1024:
                        size_str = f"{content_size} bytes"
                    elif content_size < 1024 * 1024:
                        size_str = f"{content_size / 1024:.1f} KB"
                    else:
                        size_str = f"{content_size / (1024 * 1024):.1f} MB"
                    
                    response = Response(
                        content,
                        mimetype=mimetype,
                        headers={
                            "Content-Disposition": f"attachment; filename={final_filename}",
                            "Content-Length": str(content_size)
                        }
                    )
                    
                    return response
                    
                except Exception as e:
                    return jsonify({
                        'response': f'Error exporting history: {e}',
                        'is_command': True,
                        'session_id': session_id
                    })
            else:
                response = handle_command(message, bot, session_id)
                return jsonify({
                    'response': response,
                    'is_command': True,
                    'session_id': session_id
                })
        
        ai_response = bot.send_message(message)
        
        return jsonify({
            'response': ai_response,
            'is_command': False,
            'session_id': session_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/new_session', methods=['POST'])
def new_session():
    session_id = str(uuid.uuid4())
    chat_sessions[session_id] = ollama.OllamaChat()
    return jsonify({'session_id': session_id})

@app.route('/api/clear_history', methods=['POST'])
def clear_history():
    data = request.get_json()
    session_id = data.get('session_id')
    
    if session_id in chat_sessions:
        chat_sessions[session_id].clear_history()
        return jsonify({'success': True, 'message': 'Chat history cleared'})
    
    return jsonify({'error': 'Session not found'}), 404

@app.route('/api/change_prompt', methods=['POST'])
def change_prompt():
    data = request.get_json()
    session_id = data.get('session_id')
    prompt_type = data.get('prompt_type', 'general')
    
    if session_id in chat_sessions:
        bot = chat_sessions[session_id]
        bot.change_prompt(prompt_type)
        return jsonify({'success': True, 'message': f'Changed to {prompt_type} personality'})
    
    return jsonify({'error': 'Session not found'}), 404

@app.route('/api/export_history', methods=['POST'])
def export_history():
    data = request.get_json()
    session_id = data.get('session_id')
    filename = data.get('filename')
    format_type = data.get('format', 'json')
    
    if session_id not in chat_sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    try:
        bot = chat_sessions[session_id]
        
        if format_type == 'json':
            content, final_filename = generate_json_export(bot.conversation_history, filename)
            mimetype = 'application/json'
        else:
            content, final_filename = generate_text_export(bot.conversation_history, filename)
            mimetype = 'text/plain'
        
        content_size = len(content.encode('utf-8'))
        
        response = Response(
            content,
            mimetype=mimetype,
            headers={
                "Content-Disposition": f"attachment; filename={final_filename}",
                "Content-Length": str(content_size)
            }
        )
        
        return response
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<path:filename>')
def download_file(filename):
    """Download exported chat history files"""
    try:
        safe_filename = os.path.basename(filename)
        file_path = os.path.join(os.getcwd(), safe_filename)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        if filename.endswith('.json'):
            mimetype = 'application/json'
        else:
            mimetype = 'text/plain'
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=safe_filename,
            mimetype=mimetype
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def handle_command(command, bot, session_id):
    command = command.lower().strip()
    
    if command == '/help':
        return """
Available Commands:
• /help - Show this help message
• /clear - Clear conversation history
• /change <type> - Change AI personality (general, dumb, smart)
• /export [filename] - Export chat history
• /new - Start a new chat session

Personality Types:
• general - AI-chan (friendly general assistant)
• dumb - Dumb-chan (playful and silly)
• smart - Smart-chan (intelligent and knowledgeable)
        """.strip()
    
    elif command == '/clear':
        bot.clear_history()
        return "Chat history cleared! Starting fresh conversation."
    
    elif command.startswith('/change'):
        parts = command.split()
        if len(parts) == 2:
            prompt_type = parts[1]
            available_types = ['general', 'dumb', 'smart']
            if prompt_type in available_types:
                bot.change_prompt(prompt_type)
                return f"Switched to {prompt_type.title()}-chan personality!"
            else:
                return f"Unknown personality type. Available: {', '.join(available_types)}"
        else:
            return "Usage: /change <type> (general, dumb, smart)"
    
    elif command.startswith('/export'):
        parts = command.split(maxsplit=1)
        filename = parts[1] if len(parts) > 1 else None
        try:
            exported_file = bot.export_history(filename)
            file_size = os.path.getsize(exported_file)
            size_str = f"{file_size} bytes" if file_size < 1024 else f"{file_size / 1024:.1f} KB"
            return f"Chat history exported to: {exported_file} ({size_str})"
        except Exception as e:
            return f"Error exporting history: {e}"
    
    elif command == '/new':
        new_session_id = str(uuid.uuid4())
        chat_sessions[new_session_id] = ollama.OllamaChat()
        return f"New session created! Session ID: {new_session_id}"
    
    else:
        return "Unknown command. Type /help for available commands."

@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('chat_message')
def handle_chat_message(data):
    try:
        message = data.get('message', '').strip()
        session_id = data.get('session_id')
        
        if not message or not session_id:
            emit('error', {'message': 'Invalid message or session'})
            return
        
        if session_id not in chat_sessions:
            chat_sessions[session_id] = ollama.OllamaChat()
        
        bot = chat_sessions[session_id]
        
        if message.startswith('/'):
            response = handle_command(message, bot, session_id)
            emit('command_response', {
                'response': response,
                'session_id': session_id
            })
        else:
            ai_response = bot.send_message(message)
            emit('ai_response', {
                'response': ai_response,
                'session_id': session_id
            })
            
    except Exception as e:
        emit('error', {'message': str(e)})