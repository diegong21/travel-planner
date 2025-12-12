from fastapi import FastAPI
from app.db.mongo import db

app = FastAPI(title="Travel Planner TFM", version="0.1.0")

@app.get("/health")
def health():
    # ping simple a MongoDB
    db.command("ping")
    return {"status": "ok", "mongo": "ok"}
