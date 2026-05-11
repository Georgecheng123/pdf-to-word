import os
import shutil
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager

from converter import task_manager, convert_pdf_to_word, TASKS_DIR

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    if TASKS_DIR.exists():
        shutil.rmtree(TASKS_DIR)

app = FastAPI(title="PDF to Word Converter", lifespan=lifespan)

UPLOAD_DIR = Path("/tmp/pdf2word/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

@app.post("/api/upload")
async def upload_pdf(file: UploadFile):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    task = await task_manager.create_task()

    file_path = UPLOAD_DIR / f"{task.task_id}.pdf"
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    await task_manager.update_task(task)

    background_tasks = BackgroundTasks()
    background_tasks.add_task(convert_pdf_to_word, task.task_id, str(file_path))

    return {
        "task_id": task.task_id,
        "message": "File uploaded, conversion started"
    }

@app.get("/api/status/{task_id}")
async def get_status(task_id: str):
    task = await task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task.to_dict()

@app.get("/api/download/{task_id}")
async def download_word(task_id: str):
    task = await task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "completed":
        raise HTTPException(status_code=400, detail=f"Task status: {task.status}")
    if not task.output_path or not os.path.exists(task.output_path):
        raise HTTPException(status_code=404, detail="Output file not found")

    return FileResponse(
        task.output_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="converted.docx"
    )

@app.get("/health")
async def health():
    return {"status": "ok"}