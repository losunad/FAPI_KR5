import os
from fastapi import FastAPI
from app.routers import tasks, users, admin
from app.websocket import router as websocket_router

app = FastAPI(title="FAPI KR5", version="1.0.0")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(websocket_router)

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}
