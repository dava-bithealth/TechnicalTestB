from pydantic import BaseModel
from typing import TypedDict, List

class QuestionRequest(BaseModel):
    question: str

class DocumentRequest(BaseModel):
    text: str

class AskResponse(BaseModel):
    question: str
    answer: str
    context_used: List[str]
    latency_sec: float

class AddDocumentResponse(BaseModel):
    id: int
    status: str

class StatusResponse(BaseModel):
    qdrant_ready: bool
    doc_count: int
    graph_ready: bool

class WorkflowState(TypedDict):
    question: str
    context: List[str]
    answer: str