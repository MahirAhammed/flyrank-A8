from contextlib import asynccontextmanager
from app.db import init_db
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from app.report import generate_report, get_report_by_id

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title= "PDF Generator", version= "1.0", lifespan= lifespan)

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/reports", status_code= 201)
def create_report():
    report = generate_report()
    return {"id": report["id"], "file": f"/reports/{report['id']}/file"}


@app.get("/reports/{id}")
def get_report(id: int):
    report = get_report_by_id(id)
    if report is None:
        raise HTTPException(status_code= 404, detail= "Report not found")

    return {
        "id": report["id"],
        "created_at": report["created_at"],
        "file": f"/reports/{report['id']}/file",
    }


@app.get("/reports/{id}/file")
def get_report_file(id: int):
    report = get_report_by_id(id)
    if report is None:
        raise HTTPException(status_code= 404, detail= "Report not found")

    return FileResponse(
        path=report["path"],
        media_type="application/pdf",
        filename=f"report-{id}.pdf",
    )