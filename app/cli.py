import os
import sys
import app.ollama as ollama

run_app = False 

def safe_input(prompt: str = "") -> str:
    try:
        return input(prompt).strip()
    except UnicodeDecodeError:
        try:
            print("⚠️  Unicode input issue detected. Trying alternative input method...")
            sys.stdout.write(prompt)
            sys.stdout.flush()
            line = sys.stdin.readline()
            if line.endswith('\n'):
                line = line[:-1]
            return line.strip()
        except Exception:
            print("❌ Input encoding error. Please use only ASCII characters.")
            try:
                sys.stdout.write("You (ASCII only): ")
                sys.stdout.flush()
                raw_line = sys.stdin.buffer.readline().decode('ascii', errors='ignore')
                if raw_line.endswith('\n'):
                    raw_line = raw_line[:-1]
                return raw_line.strip()
            except Exception as e:
                print(f"❌ Critical input error: {e}")
                return "/quit"

def print_welcome() -> None:
    print("\n" + "="*60)
    print("🤖 AI Chat App with Ollama")
    print("="*60)
    print("Commands:")
    print("  /quit or /exit - Exit the chat")
    print("  /clear - Clear conversation history")
    print("  /change <type> - Change Prompt Setting")
    print("  /history [filename] - Export chat history to file")
    print("  /help - Show this help message")
    print("="*60)
    print()

def print_help() -> None:
    print("\n" + "="*50)
    print("Available Commands:")
    print("  /quit or /exit - Exit the chat")
    print("  /clear - Clear conversation history")
    print("  /change <type> - Change Prompt Setting")
    print("    Available types: general, dumb, smart")
    print("  /history [filename] - Export chat history")
    print("    Examples:")
    print("      /history - Export with auto-generated filename (JSON)")
    print("      /history my_chat - Export to 'my_chat.json'")
    print("      /history my_chat.txt - Export as text file")
    print("  /help - Show this help message")
    print("="*50)
    print()

def chat() -> None:
    global run_app
    
    bot = ollama.OllamaChat()
    
    if not bot.check_ollama_connection():
        run_app = False
        return
    
    if not bot.check_model_availability():
        run_app = False
        return
    
    print_welcome()
    
    while run_app:
        try:
            user_input = safe_input("You: ")
            
            if not user_input:
                continue
            
            if user_input.lower() in ['/quit', '/exit']:
                print("\n👋 Goodbye!")
                run_app = False
                break
            elif user_input.lower() == '/clear':
                bot.clear_history()
                continue
            elif user_input.lower().startswith('/change'):
                parts = user_input.split()
                if len(parts) == 2:
                    prompt = parts[1]
                    bot.change_prompt(prompt)
                else:
                    print("Usage: /change <type>")
                    print("Available types: general, dumb, smart")
                continue
            elif user_input.lower().startswith('/history'):
                parts = user_input.split(maxsplit=1)
                filename = None
                if len(parts) == 2:
                    filename = parts[1].strip()
                
                try:
                    if filename and filename.lower().endswith('.txt'):
                        exported_file = bot.export_history(filename)
                        print(f"✅ Chat history exported to: tmp/{exported_file}")
                        print(f"📄 Format: Text")
                    else:
                        # Default to JSON format
                        exported_file = bot.export_history_json(filename)
                        print(f"✅ Chat history exported to: tmp/{exported_file}")
                        print(f"📄 Format: JSON")
                    
                    # Get full path to the file in tmp folder
                    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                    full_file_path = os.path.join(project_root, 'tmp', exported_file)
                    
                    file_size = os.path.getsize(full_file_path)
                    if file_size < 1024:
                        size_str = f"{file_size} bytes"
                    elif file_size < 1024 * 1024:
                        size_str = f"{file_size / 1024:.1f} KB"
                    else:
                        size_str = f"{file_size / (1024 * 1024):.1f} MB"
                    print(f"📊 File size: {size_str}")
                    
                except Exception as e:
                    print(f"❌ Error exporting history: {e}")
                continue
            elif user_input.lower() == '/help':
                print_help()
                continue
            
            print("AI: ", end="", flush=True)
            response = bot.send_message(user_input)
            print(response)
            print()
            
        except KeyboardInterrupt:
            print("\n\n👋 Chat interrupted. Goodbye!")
            run_app = False
            break
        except EOFError:
            print("\n\n👋 Goodbye!")
            run_app = False
            break

def run() -> None:
    # Set up proper encoding for terminal
    try:
        import locale
        locale.setlocale(locale.LC_ALL, '')
    except:
        pass  # Continue if locale setting fails
    
    # Ensure stdout/stdin use UTF-8
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stdin.reconfigure(encoding='utf-8', errors='replace')
        except:
            pass  # Continue if reconfigure fails
    
    print("Starting the AI...")
    chat()
    print("App has stopped")