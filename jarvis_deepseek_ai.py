"""
JARVIS DeepSeek AI Integration
Complete DeepSeek API integration with advanced features
"""

import sys
import json
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List

sys.path.insert(0, str(Path(__file__).parent))


class DeepSeekAI:
    """
    DeepSeek AI Agent with full capabilities:
    - DeepSeek Chat model
    - DeepSeek Coder model
    - Advanced conversation management
    - Code generation & analysis
    - Math & reasoning
    - Long context support
    """
    
    def __init__(self):
        self.api_key = self._load_api_key()
        self.base_url = "https://api.deepseek.com"
        self.chat_model = "deepseek-chat"
        self.coder_model = "deepseek-coder"
        self.conversation_history = []
        self.max_history = 1000  # Support 1000+ conversations
        self.context_window = 30  # Include 30 messages in context
        self.system_prompt = self._default_system_prompt()
        
        # Advanced conversation features
        self.conversation_sessions = []
        self.active_session_id = None
        self.user_profile = {}
        self.conversation_stats = {
            "total_messages": 0,
            "total_sessions": 0,
            "topics_discussed": [],
            "code_snippets": 0,
            "problems_solved": 0
        }
        
        # Load saved data
        self._load_sessions()
        self._load_user_profile()
        
    def _load_api_key(self) -> str:
        """Load DeepSeek API key"""
        try:
            keys_file = Path(__file__).parent / "data" / "ai_keys.json"
            if keys_file.exists():
                with open(keys_file, 'r') as f:
                    keys = json.load(f)
                    return keys.get("deepseek", "")
        except:
            pass
        return ""
    
    def reload_api_key(self):
        """Reload API key from file"""
        self.api_key = self._load_api_key()
    
    def _load_sessions(self):
        """Load conversation sessions"""
        try:
            sessions_file = Path(__file__).parent / "data" / "deepseek_sessions.json"
            if sessions_file.exists():
                with open(sessions_file, 'r') as f:
                    data = json.load(f)
                    self.conversation_sessions = data.get("sessions", [])
                    self.active_session_id = data.get("active_session", None)
                    
                    # Load active session
                    if self.active_session_id:
                        for session in self.conversation_sessions:
                            if session["id"] == self.active_session_id:
                                self.conversation_history = session.get("messages", [])
                                break
        except:
            pass
    
    def _save_sessions(self):
        """Save conversation sessions"""
        try:
            # Update active session
            if self.active_session_id:
                for session in self.conversation_sessions:
                    if session["id"] == self.active_session_id:
                        session["messages"] = self.conversation_history
                        session["updated_at"] = datetime.now().isoformat()
                        session["message_count"] = len(self.conversation_history)
                        break
            
            sessions_data = {
                "sessions": self.conversation_sessions,
                "active_session": self.active_session_id,
                "total_sessions": len(self.conversation_sessions),
                "last_updated": datetime.now().isoformat()
            }
            
            sessions_file = Path(__file__).parent / "data" / "deepseek_sessions.json"
            with open(sessions_file, 'w') as f:
                json.dump(sessions_data, f, indent=2)
        except Exception as e:
            print(f"Error saving sessions: {e}")
    
    def _load_user_profile(self):
        """Load user profile"""
        try:
            profile_file = Path(__file__).parent / "data" / "deepseek_user_profile.json"
            if profile_file.exists():
                with open(profile_file, 'r') as f:
                    self.user_profile = json.load(f)
        except:
            self.user_profile = {"name": "User", "preferences": {}, "interests": []}
    
    def _save_user_profile(self):
        """Save user profile"""
        try:
            profile_file = Path(__file__).parent / "data" / "deepseek_user_profile.json"
            with open(profile_file, 'w') as f:
                json.dump(self.user_profile, f, indent=2)
        except:
            pass
    
    def create_session(self, name: str = None) -> str:
        """Create new conversation session"""
        if not name:
            name = f"DeepSeek Session {len(self.conversation_sessions) + 1}"
        
        session_id = f"deepseek_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        new_session = {
            "id": session_id,
            "name": name,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "messages": [],
            "message_count": 0,
            "model": self.chat_model
        }
        
        self.conversation_sessions.append(new_session)
        self.active_session_id = session_id
        self.conversation_history = []
        self.conversation_stats["total_sessions"] += 1
        
        self._save_sessions()
        
        return f"✅ New DeepSeek session created: {name}\nSession ID: {session_id}"
    
    def list_sessions(self) -> str:
        """List all conversation sessions"""
        if not self.conversation_sessions:
            return "No DeepSeek sessions found."
        
        response = f"🤖 DEEPSEEK CONVERSATION SESSIONS ({len(self.conversation_sessions)} total)\n"
        response += "=" * 60 + "\n\n"
        
        for i, session in enumerate(self.conversation_sessions[-20:], 1):
            active = " 🔵 ACTIVE" if session["id"] == self.active_session_id else ""
            response += f"{i}. {session['name']}{active}\n"
            response += f"   Messages: {session.get('message_count', 0)} | Model: {session.get('model', 'chat')}\n"
            response += f"   Created: {session['created_at'][:10]}\n\n"
        
        if len(self.conversation_sessions) > 20:
            response += f"... and {len(self.conversation_sessions) - 20} more\n\n"
        
        return response
    
    def switch_session(self, index: int) -> str:
        """Switch to different session"""
        if index < 1 or index > len(self.conversation_sessions):
            return f"❌ Invalid session number. You have {len(self.conversation_sessions)} sessions."
        
        # Save current
        self._save_sessions()
        
        # Load target
        target = self.conversation_sessions[index - 1]
        self.active_session_id = target["id"]
        self.conversation_history = target.get("messages", [])
        
        return f"✅ Switched to: {target['name']}\nMessages: {len(self.conversation_history)}"
    
    def get_stats(self) -> str:
        """Get conversation statistics"""
        response = "📊 DEEPSEEK AI STATISTICS\n"
        response += "=" * 60 + "\n\n"
        response += f"Total Messages: {self.conversation_stats['total_messages']}\n"
        response += f"Total Sessions: {self.conversation_stats['total_sessions']}\n"
        response += f"Current Model: {self.chat_model}\n"
        response += f"Code Snippets Generated: {self.conversation_stats['code_snippets']}\n"
        response += f"Problems Solved: {self.conversation_stats['problems_solved']}\n\n"
        
        if self.conversation_stats['topics_discussed']:
            response += "Topics Discussed:\n"
            for topic in self.conversation_stats['topics_discussed'][-10:]:
                response += f"  • {topic}\n"
        
        return response
    
    def _default_system_prompt(self) -> str:
        """Default system prompt for DeepSeek"""
        return """You are J.A.R.V.I.S., an advanced AI assistant powered by DeepSeek.
Your capabilities:
- Expert knowledge across all domains
- Advanced reasoning and problem-solving
- Code generation and analysis
- Mathematics and scientific computing
- Creative writing and content creation
- Multi-language support
- Long-context understanding

Response guidelines:
- Be comprehensive yet concise
- Use structured formatting (markdown)
- Provide examples when helpful
- Show step-by-step reasoning for complex problems
- Be professional, courteous, and helpful
- Adapt to user's expertise level
- Ask clarifying questions when needed"""
    
    def set_model(self, model: str):
        """Set DeepSeek model"""
        models = {
            "chat": "deepseek-chat",
            "coder": "deepseek-coder",
            "code": "deepseek-coder",
            "v3": "deepseek-chat",
            "r1": "deepseek-reasoner"
        }
        if model.lower() in models:
            self.chat_model = models[model.lower()]
            return f"Model set to {model}"
        return f"Unknown model. Available: chat, coder, v3, r1"
    
    def chat(self, message: str, system_prompt: str = None, use_coder: bool = False) -> str:
        """
        Chat with DeepSeek AI
        
        Args:
            message: User message
            system_prompt: Optional custom system prompt
            use_coder: Use code-specialized model
        
        Returns:
            AI response
        """
        if not self.api_key:
            return self._demo_response(message)
        
        try:
            # Build messages
            messages = []
            
            # System prompt
            sys_prompt = system_prompt or self.system_prompt
            messages.append({"role": "system", "content": sys_prompt})
            
            # Add conversation history
            for msg in self.conversation_history[-10:]:
                messages.append({
                    "role": "user" if msg["role"] == "user" else "assistant",
                    "content": msg["content"]
                })
            
            # Current message
            messages.append({"role": "user", "content": message})
            
            # Select model
            model = self.coder_model if use_coder else self.chat_model
            
            # Make API request
            url = f"{self.base_url}/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 4096,
                "top_p": 0.95,
                "frequency_penalty": 0.5,
                "presence_penalty": 0.5,
                "stream": False
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            
            # Check response
            if response.status_code != 200:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                return f"⚠️ DeepSeek API Error: {error_msg}\n\nPlease check your API key and try again."
            
            data = response.json()
            
            # Extract response
            if "choices" in data and len(data["choices"]) > 0:
                ai_response = data["choices"][0]["message"]["content"]
                
                # Add to history
                self.conversation_history.append({
                    "role": "user",
                    "content": message,
                    "timestamp": datetime.now().isoformat()
                })
                
                self.conversation_history.append({
                    "role": "assistant",
                    "content": ai_response,
                    "timestamp": datetime.now().isoformat(),
                    "model": model
                })
                
                # Update stats
                self.conversation_stats["total_messages"] += 2
                
                # Track topics
                self._track_topics(message)
                
                # Keep only recent history
                if len(self.conversation_history) > self.max_history:
                    self.conversation_history = self.conversation_history[-self.max_history:]
                
                # Save session
                self._save_sessions()
                
                return ai_response
            
            return "I apologize, but I couldn't generate a response. Please try again."
            
        except requests.exceptions.Timeout:
            return "⚠️ Request timed out. DeepSeek is taking longer than expected. Please try again."
        except requests.exceptions.ConnectionError:
            return "⚠️ Connection error. Please check your internet connection."
        except Exception as e:
            return f"⚠️ Error: {str(e)}"
    
    def code_completion(self, code: str, language: str = "python") -> str:
        """
        Generate code completion
        
        Args:
            code: Code to complete
            language: Programming language
        
        Returns:
            Completed code
        """
        if not self.api_key:
            return "DeepSeek API key not configured"
        
        prompt = f"""Complete the following {language} code:

```{language}
{code}
```

Provide the completed code with explanations."""
        
        return self.chat(prompt, use_coder=True)
    
    def code_review(self, code: str, language: str = "python") -> str:
        """
        Review and analyze code
        
        Args:
            code: Code to review
            language: Programming language
        
        Returns:
            Code review with suggestions
        """
        prompt = f"""Please review this {language} code and provide:
1. Code quality assessment
2. Potential bugs or issues
3. Performance improvements
4. Best practices suggestions
5. Security considerations

Code:
```{language}
{code}
```

Provide detailed feedback with examples."""
        
        return self.chat(prompt, use_coder=True)
    
    def explain_code(self, code: str, language: str = "python") -> str:
        """
        Explain code in detail
        
        Args:
            code: Code to explain
            language: Programming language
        
        Returns:
            Detailed explanation
        """
        prompt = f"""Explain this {language} code step by step:

```{language}
{code}
```

Include:
- What the code does
- How it works (line by line)
- Key concepts used
- Potential improvements"""
        
        return self.chat(prompt, use_coder=True)
    
    def math_solve(self, problem: str) -> str:
        """
        Solve mathematical problems
        
        Args:
            problem: Math problem
        
        Returns:
            Solution with steps
        """
        prompt = f"""Solve this mathematical problem step by step:

{problem}

Show:
1. Problem analysis
2. Step-by-step solution
3. Final answer
4. Verification (if applicable)"""
        
        return self.chat(prompt)
    
    def translate(self, text: str, source_lang: str = "en", target_lang: str = "zh") -> str:
        """
        Translate text between languages
        
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
        
        Returns:
            Translated text
        """
        prompt = f"""Translate the following text from {source_lang} to {target_lang}:

{text}

Provide only the translation without explanations."""
        
        return self.chat(prompt)
    
    def summarize(self, text: str, max_length: int = 200) -> str:
        """
        Summarize text
        
        Args:
            text: Text to summarize
            max_length: Maximum length of summary
        
        Returns:
            Summary
        """
        prompt = f"""Summarize the following text in {max_length} words or less:

{text}

Provide a concise, accurate summary capturing the main points."""
        
        return self.chat(prompt)
    
    def analyze_sentiment(self, text: str) -> str:
        """
        Analyze sentiment of text
        
        Args:
            text: Text to analyze
        
        Returns:
            Sentiment analysis
        """
        prompt = f"""Analyze the sentiment of this text:

"{text}"

Provide:
1. Overall sentiment (positive/negative/neutral)
2. Confidence score (0-100%)
3. Key emotional indicators
4. Detailed analysis"""
        
        return self.chat(prompt)
    
    def generate_ideas(self, topic: str, count: int = 10) -> str:
        """
        Generate creative ideas
        
        Args:
            topic: Topic for ideas
            count: Number of ideas
        
        Returns:
            List of ideas
        """
        prompt = f"""Generate {count} creative and innovative ideas about:

{topic}

For each idea provide:
- Title
- Brief description
- Potential impact
- Implementation tips

Make the ideas unique and actionable."""
        
        return self.chat(prompt)
    
    def write_content(self, topic: str, content_type: str = "article", tone: str = "professional") -> str:
        """
        Generate written content
        
        Args:
            topic: Content topic
            content_type: Type (article, blog, essay, etc.)
            tone: Writing tone
        
        Returns:
            Generated content
        """
        prompt = f"""Write a {content_type} about "{topic}" with a {tone} tone.

Requirements:
- Engaging introduction
- Well-structured body
- Clear conclusion
- Professional formatting
- Accurate information
- Compelling narrative

Make it high-quality and ready to publish."""
        
        return self.chat(prompt)
    
    def _track_topics(self, message: str):
        """Track conversation topics"""
        msg_lower = message.lower()
        
        tech_keywords = [
            "python", "javascript", "java", "c++", "react", "angular", "vue",
            "machine learning", "ai", "deep learning", "neural network",
            "database", "sql", "mongodb", "postgres",
            "web development", "mobile app", "api", "rest",
            "docker", "kubernetes", "cloud", "aws", "azure",
            "algorithm", "data structure", "sorting", "searching",
            "math", "calculus", "algebra", "statistics",
            "physics", "chemistry", "biology",
            "writing", "essay", "article", "blog",
            "translation", "language", "grammar"
        ]
        
        for keyword in tech_keywords:
            if keyword in msg_lower:
                if keyword not in self.conversation_stats["topics_discussed"]:
                    self.conversation_stats["topics_discussed"].append(keyword)
                
                # Add to user profile interests
                if keyword not in self.user_profile.get("interests", []):
                    if "interests" not in self.user_profile:
                        self.user_profile["interests"] = []
                    self.user_profile["interests"].append(keyword)
                    self._save_user_profile()
                break
        
        # Track code snippets
        if any(word in msg_lower for word in ["code", "function", "class", "def ", "import ", "write a"]):
            self.conversation_stats["code_snippets"] += 1
        
        # Track problems solved
        if any(word in msg_lower for word in ["solve", "fix", "debug", "error", "problem", "help"]):
            self.conversation_stats["problems_solved"] += 1
    
    def _demo_response(self, message: str) -> str:
        """Demo response when no API key"""
        msg_lower = message.lower()
        
        if any(word in msg_lower for word in ["hello", "hi", "hey"]):
            return "Hello! I'm J.A.R.V.I.S. powered by DeepSeek AI. To unlock my full capabilities, please add your DeepSeek API key in Settings."
        
        elif "code" in msg_lower or "programming" in msg_lower:
            return "I can help with code generation, review, and debugging using DeepSeek Coder. Please add your DeepSeek API key to enable this feature."
        
        elif "math" in msg_lower:
            return "I can solve complex mathematical problems with step-by-step solutions. Please configure your DeepSeek API key to get started."
        
        else:
            return f"""I understand you asked about: "{message}"

To unlock my full DeepSeek AI capabilities:
1. Get API key from: https://platform.deepseek.com
2. Click SETTINGS in JARVIS
3. Add your DeepSeek API key
4. Save and restart

I'll then be able to help with:
- Advanced conversations
- Code generation & review
- Math problem solving
- Content writing
- Translation
- And much more!"""
    
    def get_usage_stats(self) -> Dict:
        """Get usage statistics"""
        return {
            "total_conversations": len(self.conversation_history) // 2,
            "model": self.chat_model,
            "api_key_configured": bool(self.api_key),
            "history_length": len(self.conversation_history)
        }
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        return "DeepSeek conversation history cleared."
    
    def export_conversation(self, filepath: str = None) -> str:
        """Export conversation to file"""
        if not filepath:
            filepath = Path(__file__).parent / "data" / f"deepseek_conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        export_data = {
            "conversation": self.conversation_history,
            "model": self.chat_model,
            "exported_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        return f"Conversation exported to: {filepath}"


# Test/Demo
if __name__ == "__main__":
    print("=" * 60)
    print("JARVIS DeepSeek AI - Test Mode")
    print("=" * 60)
    
    ai = DeepSeekAI()
    
    print(f"\n✅ DeepSeek AI initialized")
    print(f"🔑 API Key: {'Configured' if ai.api_key else 'Not Set'}")
    print(f"🤖 Model: {ai.chat_model}")
    print(f"💬 Conversations: {len(ai.conversation_history)}")
    print("\nCommands:")
    print("  chat [message] - Regular chat")
    print("  code [message] - Code assistance")
    print("  math [problem] - Solve math")
    print("  stats - Show statistics")
    print("  clear - Clear history")
    print("  quit - Exit\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'quit':
                print("\nJARVIS: Goodbye!")
                break
            
            if user_input.lower() == 'stats':
                stats = ai.get_usage_stats()
                print(f"\n📊 Statistics:")
                for key, value in stats.items():
                    print(f"  {key}: {value}")
                print()
                continue
            
            if user_input.lower() == 'clear':
                print(ai.clear_history())
                continue
            
            if user_input.startswith("code "):
                response = ai.chat(user_input[5:], use_coder=True)
            elif user_input.startswith("math "):
                response = ai.math_solve(user_input[5:])
            elif user_input.startswith("chat "):
                response = ai.chat(user_input[5:])
            else:
                response = ai.chat(user_input)
            
            print(f"\nJARVIS: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
