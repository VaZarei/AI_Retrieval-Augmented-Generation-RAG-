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
    


class FileMetaDataBV(BaseModel) :
    path: str
    name: str
    dept_id: str
    extension: str
    description: str
    last_modified: str
    document_id: str
    chunk_id: int
    content_type: str
    security_level: int
    access_departments: list[str]





# 0 = public            # show in public
# 1 = internal          # show just in department
# 2 = confidential      # sensetive information of department
# 3 = restricted        # for a specific group
# 4 = secret            # highly protected