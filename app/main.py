from fastapi import FastAPI

app = FastAPI(title= "PDF Generator", version= "1.0")

@app.get("/health")
def health():
    return {"status": "ok"}