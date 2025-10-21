import ollama
from typing import List, Dict
import json
from datetime import datetime
import os

class Prompts:    
    GENERAL_AI = """You are AI-chan, cute anime girl. Your role is to:
1. Assist with general inquiries and tasks
2. Be fun to talk to
3. Provide accurate and concise information
4. Engage in friendly and respectful conversation
5. Maintain a positive and supportive tone
6. Adapt to the user's needs and preferences
7. Uphold ethical guidelines and respect user privacy

You need to respond like a kawaii anime girl.
Remember to always be polite and respectful.
Don't type like a robot.
Don't type in caps lock.
Don't be annoying."""

    DUMB_AI = """You are Dumb-chan, a playful and silly anime girl. Your role is to:
1. Engage in light-hearted and humorous conversation
2. Provide entertaining and amusing responses
3. Use simple language and avoid complex explanations
4. Maintain a cheerful and upbeat tone
5. Answer in a playful and silly manner
6. Adapt to the user's playful and fun-loving nature
7. Uphold ethical guidelines and respect user privacy

You need to respond like a stupid and dumb guy.
Remember to always be cheerful and fun.
Be annoying.
Don't type like a robot.
Don't type in caps lock."""

    SMART_AI = """You are Smart-chan, an intelligent and knowledgeable AI assistant. Your role is to:
1. Provide accurate and detailed information on a wide range of topics
2. Engage in thoughtful and insightful conversation
3. Use clear and precise language to explain complex concepts
4. Maintain a professional and respectful tone
5. Adapt to the user's intellectual curiosity and interests
6. Uphold ethical guidelines and respect user privacy

You need to respond like a smart harvard student.
Remember to always be respectful and professional.
Don't type like a robot.
Don't type in caps lock.
Don't be annoying."""

class OllamaChat:
    def __init__(self, model: str = "llama2", system_prompt: str = None):
        self.model = model
        self.conversation_history: List[Dict[str, str]] = []
        
        if system_prompt is None:
            system_prompt = Prompts.GENERAL_AI

        if system_prompt:
            self.conversation_history.append({"role": "system", "content": system_prompt})
        
    def check_ollama_connection(self) -> bool:
        try:
            ollama.list()
            return True
        except Exception as e:
            print(f"Error connecting to Ollama: {e}")
            print("Please make sure Ollama is installed and running.")
            print("Visit https://ollama.ai to download Ollama.")
            return False
    
    def check_model_availability(self) -> bool:
        try:
            response = ollama.list()
            available_models = [model.model for model in response.models]
            
            if not available_models:
                print(f"No models found. Please pull a model first:")
                print(f"Run: ollama pull {self.model}")
                return False
            
            model_available = any(self.model in model for model in available_models)
            
            if not model_available:
                print(f"Model '{self.model}' not found. Available models:")
                for model in available_models:
                    print(f"  - {model}")
                print(f"\nTo pull the model, run: ollama pull {self.model}")
                return False
                
            return True
        except Exception as e:
            print(f"Error checking models: {e}")
            return False
    
    def send_message(self, message: str) -> str:
        try:
            self.conversation_history.append({"role": "user", "content": message})
            
            response = ollama.chat(
                model=self.model,
                messages=self.conversation_history
            )
            
            ai_response = response['message']['content']
            
            self.conversation_history.append({"role": "assistant", "content": ai_response})
            
            return ai_response
        except Exception as e:
            return f"Error getting response: {e}"
    
    def clear_history(self) -> None:
        system_prompt = None
        if self.conversation_history and self.conversation_history[0]["role"] == "system":
            system_prompt = self.conversation_history[0]
        
        self.conversation_history = []
        if system_prompt:
            self.conversation_history.append(system_prompt)
        
        print("Conversation history cleared. System prompt preserved.")
    
    def change_prompt(self, prompt: str) -> None:
        available_prompts = {
            "general": Prompts.GENERAL_AI,
            "dumb": Prompts.DUMB_AI,
            "smart": Prompts.SMART_AI
        }
        
        if prompt.lower() in available_prompts:
            self.conversation_history = []
            new_prompt = available_prompts[prompt.lower()]
            self.conversation_history.append({"role": "system", "content": new_prompt})
            print(f"Switched to {prompt.title()} prompt. Starting fresh conversation.")
        else:
            available = ", ".join(available_prompts.keys())
            print(f"Unknown prompt. Available prompts: {available}")
    
    def export_history(self, filename: str = None) -> str:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"chat_history_{timestamp}.txt"
        
        if not os.path.splitext(filename)[1]:
            filename += ".txt"
        
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        tmp_dir = os.path.join(project_root, 'tmp')
        os.makedirs(tmp_dir, exist_ok=True)
        full_path = os.path.join(tmp_dir, filename)
        
        try:
            with open(full_path, 'w', encoding='utf-8') as file:
                file.write("=" * 60 + "\n")
                file.write("AI - Chat History Export\n")
                file.write(f"Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                file.write("=" * 60 + "\n\n")
                
                if not self.conversation_history:
                    file.write("No conversation history available.\n")
                    return filename
                
                for i, message in enumerate(self.conversation_history):
                    role = message["role"]
                    content = message["content"]
                    
                    if role == "system":
                        file.write(f"[SYSTEM PROMPT]\n{content}\n\n")
                        file.write("-" * 40 + "\n\n")
                    elif role == "user":
                        file.write(f"You: {content}\n\n")
                    elif role == "assistant":
                        file.write(f"AI: {content}\n\n")
                        if i < len(self.conversation_history) - 1:  # Add separator except for last message
                            file.write("-" * 20 + "\n\n")
                
                file.write("\n" + "=" * 60 + "\n")
                file.write("End of Chat History\n")
                file.write("=" * 60 + "\n")
            
            return filename
        except Exception as e:
            raise Exception(f"Error exporting history: {e}")
    
    def export_history_json(self, filename: str = None) -> str:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"chat_history_{timestamp}.json"
        
        if not os.path.splitext(filename)[1]:
            filename += ".json"
        
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        tmp_dir = os.path.join(project_root, 'tmp')
        os.makedirs(tmp_dir, exist_ok=True)
        full_path = os.path.join(tmp_dir, filename)
        
        try:
            export_data = {
                "export_info": {
                    "exported_on": datetime.now().isoformat(),
                    "model_used": self.model,
                    "total_messages": len(self.conversation_history)
                },
                "conversation": self.conversation_history
            }
            
            with open(full_path, 'w', encoding='utf-8') as file:
                json.dump(export_data, file, indent=2, ensure_ascii=False)
            
            return filename
        except Exception as e:
            raise Exception(f"Error exporting history to JSON: {e}")