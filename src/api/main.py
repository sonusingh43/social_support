from fastapi import FastAPI
from src.api.routes import router as app_router
from src.api.admin import router as admin_router

app = FastAPI(title="Social Support AI - API")
app.include_router(app_router, prefix="/api")
app.include_router(admin_router)

@app.get("/health")
def health():
    return {"status": "ok"}
