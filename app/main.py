from contextlib import asynccontextmanager
from app.db import init_db
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from app.report import generate_report, get_report_by_id
from pydantic import BaseModel

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title= "PDF Generator", version= "1.0", lifespan= lifespan)

class CreateReportRequest(BaseModel):
    force: bool = False

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/reports")
def create_report(req: CreateReportRequest = CreateReportRequest()):
    report = generate_report(force = req.force)
    status = 201 if report["is_new"] else 200
    return JSONResponse(
        status_code= status,
        content= {"id": report["id"], "file": f"/reports/{report['id']}/file"}
    )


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