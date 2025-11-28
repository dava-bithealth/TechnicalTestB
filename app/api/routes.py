import time
from fastapi import APIRouter, HTTPException, Depends

from app.core.config import env
from app.schemas.models import QuestionRequest, DocumentRequest, AskResponse, AddDocumentResponse, StatusResponse
from app.services.embedding import EmbeddingService
from app.services.storage import StorageService
from app.workflows.workflow_controller import WorkflowController

router = APIRouter()

embedding_service = EmbeddingService(
    vector_size=env.VECTOR_SIZE
)

storage_service = StorageService(
    qdrant_url=env.QDRANT_URL, 
    collection_name=env.QDRANT_COLLECTION
)
 
workflow_controller = WorkflowController(
    storage_service=storage_service, 
    embedding_service=embedding_service
)

def get_embedding_service():
    return embedding_service

def get_storage_service():
    return storage_service

def get_workflow():
    return workflow_controller

@router.post("/ask", response_model=AskResponse)
def ask_question(
    req: QuestionRequest, 
    workflow: WorkflowController = Depends(get_workflow)
):
    start = time.time()
    try:
        result = workflow.run(req.question)
        latency = time.time() - start
        
        return AskResponse(
            question=req.question,
            answer=result["answer"],
            context_used=result.get("context", []),
            latency_sec=round(latency, 3)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@router.post("/add", response_model=AddDocumentResponse)
def add_document(
    req: DocumentRequest, 
    storage: StorageService = Depends(get_storage_service),
    embedder: EmbeddingService = Depends(get_embedding_service)
):
    try:
        emb = embedder.embed(req.text)
        doc_id = storage.add_document(req.text, emb)
        return AddDocumentResponse(id=doc_id, status="added")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@router.get("/status", response_model=StatusResponse)
def status(
    storage: StorageService = Depends(get_storage_service),
    workflow: WorkflowController = Depends(get_workflow)
):
    st = storage.get_status()
    return StatusResponse(
        qdrant_ready=st["qdrant_ready"],
        doc_count=st["count"],
        graph_ready=workflow is not None
    )