# Social Support AI — Full Agentic Workflow (Prototype)

This repository is a runnable prototype for the Social Support AI Workflow Automation.
It includes:
- FastAPI backend (file upload, orchestration)
- Agents (extraction, validation, eligibility, recommendation)
- Local open-source LLM integration (Ollama-compatible client)
- Redis-based review queue and simple storage
- Neo4j client for family graph linkage
- Streamlit UI for applicant chat and reviewer dashboard
- Docker Compose to bring up Redis, Neo4j, Ollama (optional), API and UI

**Important:** This is a prototype scaffold. You must install dependencies and run required services (Redis, Neo4j, Ollama) as described below.

## Quickstart (minimal)
1. Install Python dependencies:
   ```
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   export PYTHONPATH=$(pwd)/src
   ```

2. Start services (recommended using docker-compose):
   ```
   docker-compose up -d
   ```

3. Train a toy model:
   ```
   python src/models/train_model.py
   ```

4. Start API:
   ```
   uvicorn src.api.main:app --host 0.0.0.0 --port 5010
   ```

5. Start Streamlit UI (applicant chat):
   ```
   streamlit run src/ui/chatbot_ui.py
   ```

6. Start Streamlit Reviewer UI:
   ```
   streamlit run src/ui/reviewer_ui.py
   ```



