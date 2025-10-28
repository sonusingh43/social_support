from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from uuid import uuid4
from src.agents.master_orchestrator import MasterOrchestrator
from typing import List
import os

router = APIRouter()
orchestrator = MasterOrchestrator()

@router.post("/applications/submit")
async def submit_application(
    applicant_name: str = Form(...),
    applicant_email: str = Form(...),
    files: List[UploadFile] = File([]),
    application_id: str = Form(None),
):
    if application_id is None:
        application_id = str(uuid4())
    save_dir = f"/tmp/ssai_uploads/{application_id}"
    os.makedirs(save_dir, exist_ok=True)
    saved_paths = []
    for f in files:
        fname = f.filename
        path = os.path.join(save_dir, fname)
        with open(path, "wb") as fh:
            content = await f.read()
            fh.write(content)
        saved_paths.append(path)

    form = {"name": applicant_name, "email": applicant_email}

    try:
        result = orchestrator.run(application_id, saved_paths, form)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"application_id": application_id, "result": result}

@router.post("/chat")
async def chat(application_id: str = Form(...), message: str = Form(...)):
    from src.services.embeddings import retrieve_similar_chunks
    from src.api.llm import call_llm

    chunks = retrieve_similar_chunks(message, top_k=5)
    context_texts = "\n\n".join([f"[{c.get('source')}] {c.get('text')}" for c in chunks])
    system_prompt = (
        "You are an assistant for the Social Support Application. Use the documents provided to answer applicant-specific queries. "
        "Be concise, always mention sources in brackets like [filename] and suggest next steps if decision is unclear.\n\n"
    )
    prompt = f"{system_prompt}Context Documents:\n{context_texts}\n\nQuestion: {message}\n\nAnswer:"
    resp = call_llm(prompt)
    return {"answer": resp, "retrieved": chunks}
