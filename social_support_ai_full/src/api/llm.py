import os
import requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "mistral")

def call_llm(prompt: str, model: str = MODEL_NAME) -> str:
    try:
        payload = {"model": model, "prompt": prompt, "stream": False}
        r = requests.post(OLLAMA_URL, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        # Ollama responses may vary; try common keys
        if isinstance(data, dict) and 'response' in data:
            return data['response']
        if isinstance(data, dict) and 'text' in data:
            return data['text']
        return str(data)
    except Exception as e:
        # Fallback simple echo
        return "LLM call failed or Ollama not running. Fallback summary: " + (prompt[:800]) 
