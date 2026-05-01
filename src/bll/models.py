from pydantic import BaseModel
from typing import Dict, Any

class FileOutputSchema(BaseModel):
    path: str
    is_match: bool
    is_new: bool
    extension: str
    last_modified: str  # این تاریخ دقیق mtime فایل است
    size_bytes: int
    dept_id: str
    name: str
    custom_prompt: str