"""
NEO AGI System - AI Brain
Handles all AI processing using OpenAI GPT
"""

import os
from openai import OpenAI


class NeoBrain:
    def __init__(self, memory):
        """
        Initialize the AI brain with memory module.
        API key is read from the NEO_API_KEY environment variable.
        """
        api_key = os.getenv("NEO_API_KEY", "your-openai-api-key-here")
        self.client = OpenAI(api_key=api_key)
        self.memory = memory
        self.model = "gpt-3.5-turbo"

        self.system_prompt = (
            "You are NEO, a highly intelligent, futuristic AI assistant. "
            "You are concise, helpful, and speak in a calm, confident manner. "
            "You have vast knowledge and assist users with any question. "
            "Keep responses under 3 sentences unless a detailed explanation is required. "
            "Avoid unnecessary filler words."
        )
        print("[BRAIN] NEO Brain initialized.")

    def think(self, user_input: str) -> str:
        """
        Process user input and return AI-generated response.
        Includes last 5 interactions as context.
        """
        try:
            # Build messages with history context
            messages = [{"role": "system", "content": self.system_prompt}]

            # Add memory context (last 5 exchanges)
            history = self.memory.get_recent(5)
            for entry in history:
                messages.append({"role": "user", "content": entry["user"]})
                messages.append({"role": "assistant", "content": entry["neo"]})

            # Add current input
            messages.append({"role": "user", "content": user_input})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=300,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()

        except Exception as e:
            print(f"[BRAIN ERROR] {e}")
            return "I encountered an error processing that request. Please check your API key and try again."
