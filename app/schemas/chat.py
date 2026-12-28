from pydantic import BaseModel, Field
from typing import Any


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000,
        description="Question about the selected document"
    )

    document_id: str | None = Field(
        default=None,
        description="ID of the document to search"
    )

class ChatResponse(BaseModel):
    answer: str
    sources: list[dict[str, Any]]