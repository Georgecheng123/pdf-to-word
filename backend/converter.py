import os
import uuid
import asyncio
from pathlib import Path
from typing import Optional
from pdf2docx import Converter

TASKS_DIR = Path("/tmp/pdf2word/tasks")
TASKS_DIR.mkdir(parents=True, exist_ok=True)

class ConversionTask:
    def __init__(self, task_id: str):
        self.task_id = task_id
        self.status = "pending"  # pending, processing, completed, failed
        self.progress = 0
        self.error = None
        self.output_path = None

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "status": self.status,
            "progress": self.progress,
            "error": self.error,
        }

class TaskManager:
    def __init__(self):
        self.tasks: dict[str, ConversionTask] = {}
        self._lock = asyncio.Lock()

    async def create_task(self) -> ConversionTask:
        async with self._lock:
            task_id = str(uuid.uuid4())
            task = ConversionTask(task_id)
            self.tasks[task_id] = task
            return task

    async def get_task(self, task_id: str) -> Optional[ConversionTask]:
        async with self._lock:
            return self.tasks.get(task_id)

    async def update_task(self, task: ConversionTask):
        async with self._lock:
            self.tasks[task.task_id] = task

task_manager = TaskManager()

async def convert_pdf_to_word(task_id: str, pdf_path: str):
    task = await task_manager.get_task(task_id)
    if not task:
        return

    try:
        task.status = "processing"
        task.progress = 0
        await task_manager.update_task(task)

        output_dir = TASKS_DIR / task_id
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "output.docx"

        cv = Converter(pdf_path)

        def progress_callback(current, total):
            task.progress = int((current / total) * 90)
            asyncio.create_task(task_manager.update_task(task))

        cv.convert(str(output_path), start=0, end=None, callback=progress_callback)
        cv.close()

        task.status = "completed"
        task.progress = 100
        task.output_path = str(output_path)
        await task_manager.update_task(task)

    except Exception as e:
        task.status = "failed"
        task.error = str(e)
        await task_manager.update_task(task)