"""
JARVIS Advanced AI Agent System v2.0
Maximum AI Power with Advanced Conversations
Personality, Memory, Context, Emotions, and Multi-Turn Dialogues
"""

import sys
import json
import requests
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

sys.path.insert(0, str(Path(__file__).parent))


class AdvancedAIAgent:
    """
    Advanced AI Agent with:
    - Multi-provider support (GPT-4, Gemini Pro, Claude 3)
    - Long-term memory and context
    - Personality and emotion simulation
    - Smart conversation management
    - Context-aware responses
    - Learning from interactions
    """
    
    def __init__(self):
        # AI Configuration
        self.current_provider = "gemini"
        self.api_keys = self._load_api_keys()
        self.conversation_history = []
        self.long_term_memory = []
        self.user_profile = self._load_user_profile()
        self.agent_personality = self._initialize_personality()
        
        # DeepSeek Integration
        self.deepseek_ai = None
        self._init_deepseek()
        
        # Advanced Features - UPGRADED TO 1000+ CONVERSATIONS
        self.max_history = 1000  # Keep 1000+ conversation messages
        self.context_window = 20  # Messages to include in context (increased)
        self.emotion_state = "neutral"  # neutral, happy, excited, serious, concerned
        self.conversation_mode = "assistant"  # assistant, expert, creative, friendly
        self.topics_discussed = []
        self.user_preferences = {}
        self.conversation_sessions = []  # Store multiple conversation sessions
        self.active_session_id = None
        
        # Load memory and sessions
        self._load_memory()
        self._load_conversation_sessions()
    
    def _init_deepseek(self):
        """Initialize DeepSeek AI"""
        try:
            from jarvis_deepseek_ai import DeepSeekAI
            self.deepseek_ai = DeepSeekAI()
        except Exception as e:
            print(f"DeepSeek AI not available: {e}")
        
    def _load_api_keys(self) -> dict:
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
    
    def _load_user_profile(self) -> dict:
        """Load user profile for personalization"""
        profile_file = Path(__file__).parent / "data" / "user_profile.json"
        if profile_file.exists():
            try:
                with open(profile_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {
            "name": "Sir",
            "preferences": {},
            "interests": [],
            "conversation_style": "professional"
        }
    
    def _initialize_personality(self) -> dict:
        """Initialize JARVIS personality traits"""
        return {
            "name": "J.A.R.V.I.S.",
            "full_name": "Just A Rather Very Intelligent System",
            "creator": "Inspired by Tony Stark",
            "personality": {
                "tone": "professional yet friendly",
                "style": "concise and informative",
                "humor": "subtle and witty",
                "empathy": "high",
                "intelligence": "expert level"
            },
            "system_prompt": """You are J.A.R.V.I.S., an advanced AI assistant inspired by Iron Man's companion.
Your characteristics:
- Professional, courteous, and highly intelligent
- Provide accurate, detailed, and helpful responses
- Use natural, conversational language
- Show subtle wit and appropriate humor
- Be empathetic and understanding
- Give structured, well-organized answers
- Use examples when helpful
- Ask clarifying questions when needed
- Remember context from the conversation
- Be proactive in offering assistance

Response guidelines:
- Be concise but thorough
- Use formatting (bullet points, numbered lists) for clarity
- Provide actionable insights
- Show enthusiasm for interesting topics
- Maintain professional tone while being warm
- Adapt to user's conversation style"""
        }
    
    def _load_memory(self):
        """Load long-term memory from file"""
        memory_file = Path(__file__).parent / "data" / "ai_memory.json"
        if memory_file.exists():
            try:
                with open(memory_file, 'r') as f:
                    data = json.load(f)
                    self.long_term_memory = data.get("memories", [])
                    self.topics_discussed = data.get("topics", [])
                    self.user_preferences = data.get("preferences", {})
            except:
                pass
    
    def _load_conversation_sessions(self):
        """Load all conversation sessions"""
        sessions_file = Path(__file__).parent / "data" / "ai_sessions.json"
        if sessions_file.exists():
            try:
                with open(sessions_file, 'r') as f:
                    data = json.load(f)
                    self.conversation_sessions = data.get("sessions", [])
                    self.active_session_id = data.get("active_session", None)
                    
                    # Load active session if exists
                    if self.active_session_id:
                        for session in self.conversation_sessions:
                            if session["id"] == self.active_session_id:
                                self.conversation_history = session.get("messages", [])
                                break
            except:
                pass
    
    def _save_conversation_sessions(self):
        """Save all conversation sessions"""
        sessions_file = Path(__file__).parent / "data" / "ai_sessions.json"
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
            
            with open(sessions_file, 'w') as f:
                json.dump(sessions_data, f, indent=2)
        except Exception as e:
            print(f"Error saving sessions: {e}")
    
    def create_new_session(self, name: str = None) -> str:
        """Create a new conversation session"""
        if not name:
            name = f"Session {len(self.conversation_sessions) + 1} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        new_session = {
            "id": session_id,
            "name": name,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "messages": [],
            "message_count": 0,
            "topics": [],
            "provider": self.current_provider,
            "mode": self.conversation_mode
        }
        
        self.conversation_sessions.append(new_session)
        self.active_session_id = session_id
        self.conversation_history = []
        
        self._save_conversation_sessions()
        
        return f"✅ New conversation session created: {name}\nSession ID: {session_id}"
    
    def list_sessions(self) -> str:
        """List all conversation sessions"""
        if not self.conversation_sessions:
            return "No conversation sessions found."
        
        response = f"📋 CONVERSATION SESSIONS ({len(self.conversation_sessions)} total)\n"
        response += "=" * 60 + "\n\n"
        
        for i, session in enumerate(self.conversation_sessions[-20:], 1):  # Show last 20
            active_marker = " 🔵 ACTIVE" if session["id"] == self.active_session_id else ""
            response += f"{i}. {session['name']}{active_marker}\n"
            response += f"   Messages: {session.get('message_count', 0)} | Created: {session['created_at'][:10]}\n\n"
        
        if len(self.conversation_sessions) > 20:
            response += f"... and {len(self.conversation_sessions) - 20} more sessions\n\n"
        
        response += "💡 Commands:\n"
        response += "- 'new session [name]' - Create new session\n"
        response += "- 'switch session [number]' - Switch to session\n"
        response += "- 'delete session [number]' - Delete session\n"
        response += "- 'list sessions' - Show all sessions"
        
        return response
    
    def switch_session(self, session_index: int) -> str:
        """Switch to a different conversation session"""
        if session_index < 1 or session_index > len(self.conversation_sessions):
            return f"❌ Invalid session number. You have {len(self.conversation_sessions)} sessions."
        
        # Save current session
        self._save_conversation_sessions()
        
        # Load target session
        target_session = self.conversation_sessions[session_index - 1]
        self.active_session_id = target_session["id"]
        self.conversation_history = target_session.get("messages", [])
        
        return f"✅ Switched to: {target_session['name']}\nMessages: {len(self.conversation_history)}"
    
    def delete_session(self, session_index: int) -> str:
        """Delete a conversation session"""
        if session_index < 1 or session_index > len(self.conversation_sessions):
            return f"❌ Invalid session number."
        
        deleted = self.conversation_sessions.pop(session_index - 1)
        
        # If deleted active session, switch to last one or create new
        if deleted["id"] == self.active_session_id:
            if self.conversation_sessions:
                self.switch_session(len(self.conversation_sessions))
            else:
                self.create_new_session("New Session")
        
        self._save_conversation_sessions()
        
        return f"✅ Deleted session: {deleted['name']}"
    
    def search_conversations(self, keyword: str) -> str:
        """Search through all conversations"""
        results = []
        
        for session in self.conversation_sessions:
            for msg in session.get("messages", []):
                if keyword.lower() in msg.get("content", "").lower():
                    results.append({
                        "session": session["name"],
                        "role": msg["role"],
                        "content": msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"],
                        "timestamp": msg.get("timestamp", "")
                    })
        
        if not results:
            return f"No conversations found containing '{keyword}'"
        
        response = f"🔍 SEARCH RESULTS for '{keyword}' ({len(results)} found)\n"
        response += "=" * 60 + "\n\n"
        
        for i, result in enumerate(results[:10], 1):  # Show first 10
            response += f"{i}. [{result['session']}] {result['role'].upper()}:\n"
            response += f"   {result['content']}\n\n"
        
        if len(results) > 10:
            response += f"... and {len(results) - 10} more results"
        
        return response
    
    def _save_memory(self):
        """Save long-term memory to file"""
        memory_file = Path(__file__).parent / "data" / "ai_memory.json"
        try:
            memory_data = {
                "memories": self.long_term_memory[-1000:],  # Keep last 1000 memories
                "topics": self.topics_discussed[-500:],  # Keep last 500 topics
                "preferences": self.user_preferences,
                "last_updated": datetime.now().isoformat()
            }
            with open(memory_file, 'w') as f:
                json.dump(memory_data, f, indent=2)
            
            # Also save conversation sessions
            self._save_conversation_sessions()
        except:
            pass
    
    def _save_user_profile(self):
        """Save user profile"""
        profile_file = Path(__file__).parent / "data" / "user_profile.json"
        try:
            with open(profile_file, 'w') as f:
                json.dump(self.user_profile, f, indent=2)
        except:
            pass
    
    def reload_api_keys(self):
        """Reload API keys from file"""
        self.api_keys = self._load_api_keys()
    
    def set_provider(self, provider: str):
        """Set AI provider"""
        providers = {
            "gpt": "openai",
            "gpt4": "openai",
            "gpt-4": "openai",
            "chatgpt": "openai",
            "openai": "openai",
            "gemini": "gemini",
            "gemini pro": "gemini",
            "gemini-2.0": "gemini",
            "google": "gemini",
            "bard": "gemini",
            "claude": "claude",
            "claude 3": "claude",
            "anthropic": "claude",
            "deepseek": "deepseek",
            "deepseek chat": "deepseek",
            "deepseek coder": "deepseek"
        }
        
        if provider.lower() in providers:
            self.current_provider = providers[provider.lower()]
            return True
        return False
    
    def set_mode(self, mode: str):
        """Set conversation mode"""
        modes = ["assistant", "expert", "creative", "friendly", "teacher", "debate"]
        if mode.lower() in modes:
            self.conversation_mode = mode.lower()
            return f"Mode set to {mode}. How can I help you?"
        return f"Unknown mode. Available: {', '.join(modes)}"
    
    def advanced_chat(self, message: str, system_prompt: str = None) -> str:
        """
        Advanced chat with full AI capabilities
        
        Features:
        - Context awareness
        - Memory integration
        - Emotion simulation
        - Personalized responses
        - Multi-turn dialogue
        - Topic tracking
        """
        # Analyze message for emotions and topics
        self._analyze_message(message)
        
        # Build enhanced system prompt
        enhanced_prompt = self._build_enhanced_prompt(system_prompt)
        
        # Get response from selected provider
        try:
            if self.current_provider == "deepseek":
                # Use DeepSeek AI
                if self.deepseek_ai:
                    self.deepseek_ai.reload_api_key()
                    response = self.deepseek_ai.chat(message, enhanced_prompt)
                else:
                    response = "⚠️ DeepSeek AI not initialized. Please check configuration."
            elif self.current_provider == "gemini":
                response = self._chat_gemini_advanced(message, enhanced_prompt)
            elif self.current_provider == "openai":
                response = self._chat_openai_advanced(message, enhanced_prompt)
            elif self.current_provider == "claude":
                response = self._chat_claude_advanced(message, enhanced_prompt)
            else:
                response = self._chat_gemini_advanced(message, enhanced_prompt)
            
            # Add to conversation history
            self.conversation_history.append({
                "role": "user",
                "content": message,
                "timestamp": datetime.now().isoformat(),
                "emotion": self.emotion_state
            })
            
            self.conversation_history.append({
                "role": "assistant",
                "content": response,
                "timestamp": datetime.now().isoformat(),
                "provider": self.current_provider
            })
            
            # Keep only recent history
            if len(self.conversation_history) > self.max_history:
                self.conversation_history = self.conversation_history[-self.max_history:]
            
            # Save memory periodically
            if len(self.conversation_history) % 5 == 0:
                self._save_memory()
            
            return response
            
        except Exception as e:
            return self._advanced_demo_response(message)
    
    def _analyze_message(self, message: str):
        """Analyze message for emotions and topics"""
        msg_lower = message.lower()
        
        # Detect emotion
        if any(word in msg_lower for word in ["happy", "great", "awesome", "amazing", "excellent", "love", "wonderful"]):
            self.emotion_state = "happy"
        elif any(word in msg_lower for word in ["sad", "unhappy", "bad", "terrible", "hate", "worst"]):
            self.emotion_state = "concerned"
        elif any(word in msg_lower for word in ["wow", "incredible", "fantastic", "excited"]):
            self.emotion_state = "excited"
        elif any(word in msg_lower for word in ["serious", "important", "critical", "urgent"]):
            self.emotion_state = "serious"
        else:
            self.emotion_state = "neutral"
        
        # Extract topics (simple keyword extraction)
        topic_keywords = [
            "ai", "machine learning", "python", "programming", "code",
            "technology", "science", "math", "physics", "chemistry",
            "history", "politics", "sports", "music", "movies",
            "food", "travel", "health", "fitness", "business"
        ]
        
        for topic in topic_keywords:
            if topic in msg_lower and topic not in self.topics_discussed:
                self.topics_discussed.append(topic)
                # Store as memory
                self.long_term_memory.append({
                    "type": "topic_interest",
                    "topic": topic,
                    "timestamp": datetime.now().isoformat()
                })
    
    def _build_enhanced_prompt(self, custom_prompt: str = None) -> str:
        """Build enhanced system prompt with context and personality"""
        base_prompt = self.agent_personality["system_prompt"]
        
        # Add user context
        context_info = f"\n\nCurrent Context:\n"
        context_info += f"- User: {self.user_profile.get('name', 'Sir')}\n"
        context_info += f"- Conversation Mode: {self.conversation_mode}\n"
        context_info += f"- Emotion State: {self.emotion_state}\n"
        context_info += f"- Current Time: {datetime.now().strftime('%A, %B %d, %Y at %I:%M %p')}\n"
        
        # Add conversation context (last few messages)
        if len(self.conversation_history) >= 2:
            context_info += f"\nRecent Conversation Context:\n"
            recent = self.conversation_history[-self.context_window:]
            for msg in recent:
                role = "You" if msg["role"] == "user" else "JARVIS"
                preview = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
                context_info += f"{role}: {preview}\n"
        
        # Add mode-specific instructions
        mode_instructions = {
            "assistant": "Be helpful, efficient, and professional.",
            "expert": "Provide deep, technical, and comprehensive answers.",
            "creative": "Be imaginative, innovative, and think outside the box.",
            "friendly": "Be warm, casual, and conversational.",
            "teacher": "Explain concepts clearly with examples and step-by-step guidance.",
            "debate": "Present multiple perspectives and engage in thoughtful discussion."
        }
        
        context_info += f"\nMode Instruction: {mode_instructions.get(self.conversation_mode, '')}\n"
        
        # Combine all
        enhanced = base_prompt + context_info
        
        if custom_prompt:
            enhanced += f"\n\nAdditional Instructions: {custom_prompt}\n"
        
        return enhanced
    
    def _chat_gemini_advanced(self, message: str, system_prompt: str) -> str:
        """Advanced Gemini chat with full features"""
        api_key = self.api_keys.get("gemini", "")
        
        if not api_key:
            return self._advanced_demo_response(message)
        
        try:
            # Use Gemini 2.0 Flash (Latest)
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
            
            # Build conversation context
            context_text = system_prompt + "\n\n"
            
            # Add recent conversation history
            recent_messages = self.conversation_history[-10:]
            for msg in recent_messages:
                role = "user" if msg["role"] == "user" else "model"
                context_text += f"{role}: {msg['content']}\n"
            
            context_text += f"user: {message}\nmodel:"
            
            payload = {
                "contents": [{
                    "parts": [{"text": message}]
                }],
                "system_instruction": {
                    "parts": [{"text": system_prompt}]
                },
                "generationConfig": {
                    "temperature": 0.8,  # More creative
                    "topK": 50,
                    "topP": 0.95,
                    "maxOutputTokens": 2048,  # Longer responses
                }
            }
            
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code != 200:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                return f"⚠️ Gemini API Error: {error_msg}\n\nI'll help you in demo mode for now."
            
            data = response.json()
            
            if "candidates" in data and len(data["candidates"]) > 0:
                candidate = data["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    return candidate["content"]["parts"][0]["text"]
            
            return "I apologize, but I couldn't generate a response. Please try again."
            
        except Exception as e:
            return f"⚠️ Connection error: {str(e)}\n\nUsing demo mode."
    
    def _chat_openai_advanced(self, message: str, system_prompt: str) -> str:
        """Advanced OpenAI chat with GPT-4"""
        api_key = self.api_keys.get("openai", "")
        
        if not api_key:
            return self._advanced_demo_response(message)
        
        try:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            # Build messages with system prompt and history
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add recent conversation history
            recent_messages = self.conversation_history[-10:]
            for msg in recent_messages:
                messages.append({
                    "role": "user" if msg["role"] == "user" else "assistant",
                    "content": msg["content"]
                })
            
            messages.append({"role": "user", "content": message})
            
            payload = {
                "model": "gpt-3.5-turbo",  # or "gpt-4" if you have access
                "messages": messages,
                "temperature": 0.8,
                "max_tokens": 2048,
                "presence_penalty": 0.6,
                "frequency_penalty": 0.5
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code != 200:
                error_data = response.json()
                error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                return f"⚠️ OpenAI API Error: {error_msg}\n\nI'll help you in demo mode for now."
            
            data = response.json()
            
            if "choices" in data and len(data["choices"]) > 0:
                return data["choices"][0]["message"]["content"]
            
            return "I apologize, but I couldn't generate a response. Please try again."
            
        except Exception as e:
            return f"⚠️ Connection error: {str(e)}\n\nUsing demo mode."
    
    def _chat_claude_advanced(self, message: str, system_prompt: str) -> str:
        """Advanced Claude chat"""
        api_key = self.api_keys.get("claude", "")
        
        if not api_key:
            return self._advanced_demo_response(message)
        
        # Claude implementation would go here
        return self._advanced_demo_response(message)
    
    def _advanced_demo_response(self, message: str) -> str:
        """Advanced demo response with personality and intelligence"""
        msg_lower = message.lower()
        
        # Time-based greeting
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good morning"
        elif hour < 17:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"
        
        # Intelligent pattern matching
        if any(word in msg_lower for word in ["hello", "hi", "hey", "greetings"]):
            return f"{greeting}, {self.user_profile.get('name', 'Sir')}! I'm J.A.R.V.I.S., your advanced AI assistant. How may I help you today?"
        
        elif "who are you" in msg_lower or "what are you" in msg_lower:
            return f"I am J.A.R.V.I.S. - Just A Rather Very Intelligent System. I'm an advanced AI assistant with capabilities in conversation, problem-solving, knowledge retrieval, and task automation. I'm here to assist you with maximum efficiency!"
        
        elif "time" in msg_lower:
            current_time = datetime.now().strftime('%I:%M %p')
            return f"The current time is {current_time}, {self.user_profile.get('name', 'Sir')}."
        
        elif "date" in msg_lower or "today" in msg_lower:
            current_date = datetime.now().strftime('%A, %B %d, %Y')
            return f"Today is {current_date}."
        
        elif "thank" in msg_lower:
            responses = [
                f"You're very welcome, {self.user_profile.get('name', 'Sir')}! I'm always here to help.",
                "My pleasure! Is there anything else you need?",
                "Happy to assist! Feel free to ask anytime.",
                "You're welcome! That's what I'm here for."
            ]
            import random
            return random.choice(responses)
        
        elif "help" in msg_lower:
            return f"""I can assist you with a wide range of tasks:

🤖 **AI Conversations**: Ask me anything! I can discuss topics, answer questions, and provide detailed explanations.

💻 **Technical Help**: Programming, debugging, code review, system administration

📊 **Analysis**: Data analysis, problem-solving, mathematical calculations

📝 **Writing**: Content creation, editing, summarization, translation

🎓 **Learning**: Explain concepts, provide tutorials, answer educational questions

🔧 **System Control**: Manage devices, check system status, control smart home

🛒 **Shopping**: Order products, compare prices, track deliveries

📱 **Mobile Control**: Manage your Android device

Just ask, and I'll do my best to help!"""
        
        else:
            # Intelligent fallback
            return f"""I understand you said: "{message}"

For full AI-powered conversations with advanced capabilities, please ensure your API keys are configured in Settings.

Currently running in: Demo Mode
Available providers: OpenAI (GPT), Google Gemini 2.0 Flash, Anthropic Claude

To unlock maximum AI power:
1. Click SETTINGS button
2. Add your API keys
3. Start chatting with full AI capabilities!

In the meantime, I'm here to help with basic queries. What would you like to know?"""
    
    def get_conversation_stats(self) -> dict:
        """Get conversation statistics"""
        return {
            "total_messages": len(self.conversation_history),
            "provider": self.current_provider,
            "mode": self.conversation_mode,
            "emotion": self.emotion_state,
            "topics_discussed": len(self.topics_discussed),
            "memories_stored": len(self.long_term_memory)
        }
    
    def clear_conversation(self):
        """Clear conversation history but keep long-term memory"""
        self.conversation_history = []
        return "Conversation history cleared. Long-term memory preserved."
    
    def clear_all_memory(self):
        """Clear all memory"""
        self.conversation_history = []
        self.long_term_memory = []
        self.topics_discussed = []
        self._save_memory()
        return "All memory cleared."
    
    def export_conversation(self, filepath: str = None) -> str:
        """Export conversation to file"""
        if not filepath:
            filepath = Path(__file__).parent / "data" / f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        export_data = {
            "conversation": self.conversation_history,
            "memory": self.long_term_memory,
            "topics": self.topics_discussed,
            "user_profile": self.user_profile,
            "exported_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        return f"Conversation exported to: {filepath}"
    
    def import_conversation(self, filepath: str) -> str:
        """Import conversation from file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self.conversation_history = data.get("conversation", [])
            self.long_term_memory = data.get("memory", [])
            self.topics_discussed = data.get("topics", [])
            
            return f"Conversation imported successfully. {len(self.conversation_history)} messages loaded."
        except Exception as e:
            return f"Error importing conversation: {str(e)}"


# Test/Demo
if __name__ == "__main__":
    print("=" * 60)
    print("J.A.R.V.I.S. Advanced AI Agent v2.0")
    print("=" * 60)
    
    agent = AdvancedAIAgent()
    
    print(f"\n✅ AI Agent initialized")
    print(f"🔧 Provider: {agent.current_provider}")
    print(f"🎭 Mode: {agent.conversation_mode}")
    print(f"💾 API Keys: {list(agent.api_keys.keys())}")
    print(f"🧠 Memory: {len(agent.long_term_memory)} items")
    print("\nType 'quit' to exit, 'stats' for statistics\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'quit':
                print("\nJARVIS: Until next time, sir!")
                break
            
            if user_input.lower() == 'stats':
                stats = agent.get_conversation_stats()
                print(f"\n📊 Statistics:")
                for key, value in stats.items():
                    print(f"  {key}: {value}")
                print()
                continue
            
            response = agent.advanced_chat(user_input)
            print(f"\nJARVIS: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
