import os
import uuid
import asyncio
from pathlib import Path
from typing import Optional
from concurrent.futures import ThreadPoolExecutor
from pdf2docx import Converter

TASKS_DIR = Path("/tmp/pdf2word/tasks")
TASKS_DIR.mkdir(parents=True, exist_ok=True)

_executor = ThreadPoolExecutor(max_workers=2)

class ConversionTask:
    def __init__(self, task_id: str, original_name: str = ""):
        self.task_id = task_id
        self.original_name = original_name
        self.status = "pending"
        self.progress = 0
        self.error = None
        self.output_path = None

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "status": self.status,
            "progress": self.progress,
            "error": self.error,
            "original_name": self.original_name,
        }

class TaskManager:
    def __init__(self):
        self.tasks: dict[str, ConversionTask] = {}
        self._lock = asyncio.Lock()

    async def create_task(self, original_name: str = "") -> ConversionTask:
        async with self._lock:
            task_id = str(uuid.uuid4())
            task = ConversionTask(task_id, original_name)
            self.tasks[task_id] = task
            return task

    async def get_task(self, task_id: str) -> Optional[ConversionTask]:
        async with self._lock:
            return self.tasks.get(task_id)

    async def update_task(self, task: ConversionTask):
        async with self._lock:
            self.tasks[task.task_id] = task

task_manager = TaskManager()

def _do_convert(task_id: str, pdf_path: str, output_path: str):
    cv = Converter(pdf_path)
    cv.convert(str(output_path), start=0, end=None)
    cv.close()

async def convert_pdf_to_word(task_id: str, pdf_path: str):
    task = await task_manager.get_task(task_id)
    if not task:
        return

    try:
        task.status = "processing"
        task.progress = 10
        await task_manager.update_task(task)

        output_dir = TASKS_DIR / task_id
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "output.docx"

        loop = asyncio.get_event_loop()
        await loop.run_in_executor(_executor, _do_convert, task_id, pdf_path, str(output_path))

        task.status = "completed"
        task.progress = 100
        task.output_path = str(output_path)
        await task_manager.update_task(task)

    except Exception as e:
        task.status = "failed"
        task.error = str(e)
        await task_manager.update_task(task)