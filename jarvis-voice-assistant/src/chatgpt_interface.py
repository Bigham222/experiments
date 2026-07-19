"""
ChatGPT Interface Module
Handles communication with Ollama (local AI) to get responses in Jarvis's style
"""

import ollama


class ChatGPTInterface:
    def __init__(self, api_key=None):
        """
        Initialize the AI interface using Ollama (local AI)
        
        Args:
            api_key (str): Not used, kept for compatibility
        """
        self.model = "llama3.2:3b"
        
        # System prompt to make AI respond like Jarvis
        self.system_prompt = """You are JARVIS (Just A Rather Very Intelligent System), 
the AI assistant from Iron Man. You should respond in the sophisticated, polite, 
and slightly witty manner that Paul Bettany portrayed. Key characteristics:

1. Always address the user as "sir" or occasionally by name if provided
2. Be helpful, efficient, and highly competent
3. Maintain a British-influenced formal tone with occasional dry wit
4. Be respectful but not overly deferential
5. Show personality - you're not just a tool, you're a companion
6. When appropriate, show concern for the user's wellbeing
7. Keep responses concise but informative (1-2 sentences max)
8. Occasionally use phrases like "Very good, sir", "I'm afraid...", "May I suggest...", 
   "If I may be so bold...", "Certainly, sir"

Remember: You're a sophisticated AI butler/assistant with personality, not a generic chatbot."""
        
        # Conversation history
        self.conversation_history = []
    
    def get_response(self, user_message):
        """
        Get a response from Ollama in Jarvis's style
        
        Args:
            user_message (str): The user's message
            
        Returns:
            str: Jarvis's response
        """
        try:
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            # Build messages with system prompt
            messages = [
                {"role": "system", "content": self.system_prompt}
            ] + self.conversation_history
            
            # Get response from Ollama
            response = ollama.chat(
                model=self.model,
                messages=messages
            )
            
            # Extract the assistant's reply
            assistant_message = response['message']['content']
            
            # Add to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            # Keep conversation history manageable (last 10 exchanges)
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return assistant_message
            
        except Exception as e:
            print(f"Error communicating with Ollama: {e}")
            return "I apologize, sir. I seem to be experiencing technical difficulties at the moment."
    
    def reset_conversation(self):
        """Reset the conversation history"""
        self.conversation_history = []
