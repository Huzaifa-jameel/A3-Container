from pydantic import BaseModel, Field
from typing import Optional

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)
    done: Optional[bool] = False

class TaskUpdate(BaseModel):
    title: str = Field(..., min_length=1)
    done: bool

class TaskResponse(BaseModel):
    id: int
    title: str
    done: bool