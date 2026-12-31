from fastapi import FastAPI
import os

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Hello Safir v2"}

@app.get("/health")
def health():
    return {"status": "ok"}

memory_hog = []

@app.get("/crash")
def crash():
    os._exit(1)

@app.get("/memory")
def memory():
    memory_hog.append(b"x" * (50 * 1024 * 1024))
    return {"used_mb": len(memory_hog) * 50}