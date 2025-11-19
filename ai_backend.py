"""
AI Backend Module
Handles communication with AI providers (OpenAI or local Ollama).
"""

import os
import sys
from typing import Optional


class AIBackend:
    """Manages AI provider connection and responses."""
    
    def __init__(self):
        """Initialize AI backend based on configuration."""
        self.provider = os.getenv("AI_PROVIDER", "openai").lower()
        
        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "ollama":
            self._init_ollama()
        else:
            raise ValueError(f"Unknown AI provider: {self.provider}")
        
        self.system_prompt = """You are a helpful AI email assistant. You help users:
- Read and analyze emails
- Draft professional responses
- Summarize email content
- Categorize and prioritize messages
- Search and filter emails

Be concise, professional, and helpful. When drafting emails, use appropriate 
business etiquette. When summarizing, highlight key points and action items."""
    
    def _init_openai(self):
        """Initialize OpenAI API."""
        try:
            from openai import OpenAI
            
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in .env file")
            
            self.client = OpenAI(api_key=api_key)
            self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
            
        except ImportError:
            print("Error: openai package not installed. Run: pip install openai")
            sys.exit(1)
    
    def _init_ollama(self):
        """Initialize Ollama for local LLM."""
        try:
            import requests
            
            # Check if Ollama is running
            try:
                response = requests.get("http://localhost:11434/api/tags", timeout=5)
                if response.status_code != 200:
                    raise ConnectionError("Ollama not responding")
            except:
                raise ConnectionError(
                    "Cannot connect to Ollama. Make sure Ollama is installed and running.\n"
                    "Download from: https://ollama.ai/\n"
                    "Then run: ollama serve"
                )
            
            self.ollama_url = "http://localhost:11434/api/generate"
            self.model = os.getenv("OLLAMA_MODEL", "llama3.2")
            self.requests = requests
            
        except ImportError:
            print("Error: requests package not installed. Run: pip install requests")
            sys.exit(1)
    
    def generate_response(self, prompt: str, max_tokens: int = 500) -> str:
        """
        Generate AI response to a prompt.
        
        Args:
            prompt: The user's query or request
            max_tokens: Maximum length of response
            
        Returns:
            AI-generated response text
        """
        if self.provider == "openai":
            return self._generate_openai(prompt, max_tokens)
        elif self.provider == "ollama":
            return self._generate_ollama(prompt, max_tokens)
    
    def _generate_openai(self, prompt: str, max_tokens: int) -> str:
        """Generate response using OpenAI API."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _generate_ollama(self, prompt: str, max_tokens: int) -> str:
        """Generate response using local Ollama."""
        try:
            full_prompt = f"{self.system_prompt}\n\nUser: {prompt}\n\nAssistant:"
            
            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": 0.7
                }
            }
            
            response = self.requests.post(
                self.ollama_url,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()["response"].strip()
            else:
                return f"Error: Ollama returned status {response.status_code}"
        
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def analyze_email_importance(self, email_data: dict) -> dict:
        """
        Analyze email importance and sentiment.
        
        Args:
            email_data: Dictionary with 'subject', 'from', 'body'
            
        Returns:
            Dictionary with importance score and analysis
        """
        prompt = f"""Analyze this email and rate its importance (1-10) and sentiment:

From: {email_data.get('from', 'Unknown')}
Subject: {email_data.get('subject', 'No subject')}

{email_data.get('body', '')[:500]}

Respond in this format:
Importance: [1-10]
Sentiment: [positive/neutral/negative]
Reason: [brief explanation]"""
        
        response = self.generate_response(prompt, max_tokens=200)
        
        # Parse response (basic parsing, could be improved)
        importance = 5  # default
        sentiment = "neutral"
        
        for line in response.split('\n'):
            if 'importance:' in line.lower():
                try:
                    importance = int(''.join(filter(str.isdigit, line)))
                except:
                    pass
            if 'sentiment:' in line.lower():
                line_lower = line.lower()
                if 'positive' in line_lower:
                    sentiment = 'positive'
                elif 'negative' in line_lower:
                    sentiment = 'negative'
        
        return {
            'importance': importance,
            'sentiment': sentiment,
            'analysis': response
        }

