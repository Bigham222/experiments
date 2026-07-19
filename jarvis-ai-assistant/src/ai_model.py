"""AI model integration for processing user queries."""

import os
from typing import Optional, List, Dict
from openai import OpenAI
from anthropic import Anthropic


class AIModel:
    """Handles AI model interactions for conversational responses."""
    
    def __init__(self, provider="openai", model=None, api_key=None):
        """
        Initialize the AI model.
        
        Args:
            provider: AI provider ('openai' or 'anthropic')
            model: Specific model to use (auto-selected if None)
            api_key: API key for the provider (uses env var if None)
        """
        self.provider = provider
        self.conversation_history = []
        
        if provider == "openai":
            self.model = model or "gpt-4o-mini"
            self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        elif provider == "anthropic":
            self.model = model or "claude-3-5-sonnet-20241022"
            self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        else:
            raise ValueError(f"Unknown provider: {provider}")
        
        # Set system prompt for Jarvis-like personality
        self.system_prompt = (
            "You are Jarvis, an intelligent AI assistant inspired by Tony Stark's AI. "
            "You are helpful, witty, sophisticated, and efficient. "
            "Provide concise yet informative responses. "
            "You communicate through voice, so keep responses natural and conversational. "
            "Avoid overly long explanations unless requested."
        )
    
    def generate_response(self, user_input: str, context: Optional[Dict] = None) -> str:
        """
        Generate a response to the user's input.
        
        Args:
            user_input: The user's query or statement
            context: Optional context information
            
        Returns:
            AI-generated response text
        """
        try:
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_input
            })
            
            # Generate response based on provider
            if self.provider == "openai":
                response_text = self._generate_openai_response()
            elif self.provider == "anthropic":
                response_text = self._generate_anthropic_response()
            else:
                response_text = "I apologize, but I'm having trouble processing your request."
            
            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": response_text
            })
            
            # Keep conversation history manageable (last 10 exchanges)
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return response_text
            
        except Exception as e:
            print(f"❌ Error generating response: {e}")
            return "I apologize, but I encountered an error processing your request."
    
    def _generate_openai_response(self) -> str:
        """Generate response using OpenAI API."""
        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.conversation_history
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=300
        )
        
        return response.choices[0].message.content
    
    def _generate_anthropic_response(self) -> str:
        """Generate response using Anthropic API."""
        response = self.client.messages.create(
            model=self.model,
            system=self.system_prompt,
            messages=self.conversation_history,
            temperature=0.7,
            max_tokens=300
        )
        
        return response.content[0].text
    
    def reset_conversation(self):
        """Clear the conversation history."""
        self.conversation_history = []
        print("🔄 Conversation history cleared")
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the current conversation."""
        if not self.conversation_history:
            return "No conversation history."
        
        summary = []
        for msg in self.conversation_history[-6:]:  # Last 3 exchanges
            role = msg["role"].capitalize()
            content = msg["content"][:100]  # Truncate long messages
            summary.append(f"{role}: {content}")
        
        return "\n".join(summary)
    
    def set_system_prompt(self, prompt: str):
        """
        Update the system prompt to change AI behavior.
        
        Args:
            prompt: New system prompt
        """
        self.system_prompt = prompt
        print("✅ System prompt updated")


if __name__ == "__main__":
    # Test the AI model
    print("Testing AI Model Integration...\n")
    
    # Initialize model (defaults to OpenAI)
    ai = AIModel(provider="openai")
    
    # Test conversation
    test_queries = [
        "Hello Jarvis, how are you?",
        "What's the weather like today?",
        "Tell me a joke about AI"
    ]
    
    for query in test_queries:
        print(f"\n👤 User: {query}")
        response = ai.generate_response(query)
        print(f"🤖 Jarvis: {response}")
    
    print("\n" + "="*50)
    print("Conversation Summary:")
    print(ai.get_conversation_summary())
    print("\n✅ AI model test complete!")
