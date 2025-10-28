import os, requests
OLLAMA_URL = os.getenv('OLLAMA_URL','http://localhost:11434/api/generate')
MODEL = os.getenv('OLLAMA_MODEL','mistral')

class LocalLLM:
    def __init__(self, model_name=None, base_url=None):
        self.model = model_name or MODEL
        self.base_url = base_url or OLLAMA_URL

    def query(self, prompt: str):
        try:
            payload = {'model': self.model, 'prompt': prompt, 'stream': False}
            r = requests.post(self.base_url, json=payload, timeout=60)
            r.raise_for_status()
            data = r.json()
            if isinstance(data, dict) and 'response' in data:
                return data['response']
            if isinstance(data, dict) and 'text' in data:
                return data['text']
            return str(data)
        except Exception as e:
            return f"LLM call failed: {str(e)}. Prompt preview: {prompt[:400]}" 
