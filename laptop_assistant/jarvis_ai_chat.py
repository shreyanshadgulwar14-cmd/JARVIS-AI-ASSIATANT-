"""
JARVIS AI Chat Module
ChatGPT/Gemini integration for intelligent conversations
"""

import sys
import json
import requests
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))


class AIChatEngine:
    """
    AI Chat engine supporting multiple providers:
    - ChatGPT (OpenAI)
    - Gemini (Google)
    - Claude (Anthropic)
    """
    
    def __init__(self):
        self.conversation_history = []
        self.current_provider = "gemini"  # Default to Gemini 2.0 Flash (latest)
        self.api_keys = self._load_api_keys()
        self.max_history = 20  # Keep last 20 messages
        
    def _load_api_keys(self):
        """Load API keys from config"""
        keys = {}
        try:
            keys_file = Path(__file__).parent / "data" / "ai_keys.json"
            if keys_file.exists():
                with open(keys_file, 'r') as f:
                    keys = json.load(f)
        except:
            pass
        return keys
    
    def reload_api_keys(self):
        """Reload API keys from file"""
        self.api_keys = self._load_api_keys()
    
    def set_provider(self, provider: str):
        """Set AI provider (gemini, openai, claude)"""
        if provider in ["gemini", "openai", "claude"]:
            self.current_provider = provider
            return True
        return False
    
    def chat(self, message: str, system_prompt: str = None) -> str:
        """
        Send message to AI and get response
        
        Args:
            message: User message
            system_prompt: Optional system prompt
            
        Returns:
            AI response text
        """
        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": message,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only recent history
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]
        
        # Get response from selected provider
        try:
            if self.current_provider == "gemini":
                response = self._chat_gemini(message, system_prompt)
            elif self.current_provider == "openai":
                response = self._chat_openai(message, system_prompt)
            elif self.current_provider == "claude":
                response = self._chat_claude(message, system_prompt)
            else:
                response = self._chat_gemini(message, system_prompt)  # Default
            
            # Add AI response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": response,
                "timestamp": datetime.now().isoformat()
            })
            
            return response
            
        except Exception as e:
            return f"AI Error: {str(e)}"
    
    def _chat_gemini(self, message: str, system_prompt: str = None) -> str:
        """Chat with Google Gemini - Updated API"""
        api_key = self.api_keys.get("gemini", "")
        
        if not api_key:
            # Fallback: Use free Gemini API or return demo response
            return self._demo_response(message)
        
        try:
            # Build conversation context
            context = ""
            if system_prompt:
                context += f"{system_prompt}\n\n"
            
            # Add recent history
            for msg in self.conversation_history[-5:]:
                if msg["role"] == "user":
                    context += f"User: {msg['content']}\n"
                else:
                    context += f"Assistant: {msg['content']}\n"
            
            context += f"User: {message}\nAssistant:"
            
            # NEW Gemini API endpoint - Using Gemini 2.0 Flash (Latest)
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
            
            payload = {
                "contents": [{
                    "parts": [{
                        "text": message  # Just send the current message
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "topK": 40,
                    "topP": 0.95,
                    "maxOutputTokens": 1024,
                }
            }
            
            # Add conversation history if exists
            if len(self.conversation_history) > 1:
                # Build system instruction from history
                history_text = ""
                for msg in self.conversation_history[-5:-1]:  # Exclude current message
                    role = "user" if msg["role"] == "user" else "model"
                    history_text += f"{role}: {msg['content']}\n"
                
                if history_text:
                    payload["system_instruction"] = {
                        "parts": [{"text": history_text}]
                    }
            
            response = requests.post(url, json=payload, timeout=30)
            
            # Check if response is successful
            if response.status_code != 200:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                return f"Gemini API Error: {error_msg}\n\nUsing demo mode instead."
            
            data = response.json()
            
            # Parse response
            if "candidates" in data and len(data["candidates"]) > 0:
                candidate = data["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    return candidate["content"]["parts"][0]["text"]
                else:
                    return "Gemini: No response generated."
            else:
                return f"Gemini Error: No candidates in response"
                
        except requests.exceptions.RequestException as e:
            return f"Gemini Connection Error: {str(e)}\n\nUsing demo mode instead."
        except Exception as e:
            return f"Gemini Error: {str(e)}\n\nUsing demo mode instead."
    
    def _chat_openai(self, message: str, system_prompt: str = None) -> str:
        """Chat with OpenAI GPT"""
        api_key = self.api_keys.get("openai", "")
        
        if not api_key:
            return self._demo_response(message)
        
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # Add history
        for msg in self.conversation_history[-10:]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        messages.append({"role": "user", "content": message})
        
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        data = response.json()
        
        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        else:
            return f"OpenAI Error: {data.get('error', {}).get('message', 'Unknown error')}"
    
    def _chat_claude(self, message: str, system_prompt: str = None) -> str:
        """Chat with Anthropic Claude"""
        api_key = self.api_keys.get("claude", "")
        
        if not api_key:
            return self._demo_response(message)
        
        # Claude API implementation would go here
        return self._demo_response(message)
    
    def _demo_response(self, message: str) -> str:
        """Demo response when no API key is configured"""
        message_lower = message.lower()
        
        # Simple pattern matching for demo
        if "hello" in message_lower or "hi" in message_lower:
            return "Hello! I'm JARVIS, your AI assistant. How can I help you today?"
        elif "time" in message_lower:
            now = datetime.now()
            return f"The current time is {now.strftime('%I:%M %p')}."
        elif "date" in message_lower:
            now = datetime.now()
            return f"Today is {now.strftime('%A, %B %d, %Y')}."
        elif "weather" in message_lower:
            return "I can check the weather for you. Which city would you like to know about?"
        elif "thank" in message_lower:
            return "You're welcome! I'm here to help anytime."
        elif "who are you" in message_lower:
            return "I'm JARVIS - Just A Rather Very Intelligent System. Your personal AI assistant inspired by Iron Man!"
        elif "help" in message_lower:
            return "I can help with: answering questions, controlling devices, placing orders, checking weather, managing tasks, and much more. Just ask!"
        else:
            return f"I understand you said: '{message}'. For full AI conversations, please add your Gemini or OpenAI API key in the AI settings. I'm ready to assist!"
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> list:
        """Get conversation history"""
        return self.conversation_history
    
    def save_history(self, filepath: str = None):
        """Save conversation history to file"""
        if not filepath:
            filepath = Path(__file__).parent / "data" / "conversation_history.json"
        
        with open(filepath, 'w') as f:
            json.dump(self.conversation_history, f, indent=2)
    
    def load_history(self, filepath: str = None):
        """Load conversation history from file"""
        if not filepath:
            filepath = Path(__file__).parent / "data" / "conversation_history.json"
        
        if Path(filepath).exists():
            with open(filepath, 'r') as f:
                self.conversation_history = json.load(f)


# Test/Demo
if __name__ == "__main__":
    print("=" * 60)
    print("JARVIS AI Chat - Test Mode")
    print("=" * 60)
    
    ai = AIChatEngine()
    
    print("\nAI Chat Engine initialized")
    print(f"Current provider: {ai.current_provider}")
    print(f"API keys loaded: {list(ai.api_keys.keys())}")
    print("\nType 'quit' to exit\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'quit':
                print("\nJARVIS: Goodbye!")
                break
            
            response = ai.chat(user_input)
            print(f"\nJARVIS: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
