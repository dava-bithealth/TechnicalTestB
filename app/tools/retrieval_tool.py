from typing import List
from app.services.storage import StorageService
from app.services.embedding import EmbeddingService
from app.schemas.models import WorkflowState

class RetrievalTools:
    def __init__(self, storage_service: StorageService, embedding_service: EmbeddingService):
        self.storage = storage_service
        self.embedder = embedding_service

    def perform_retrieval(self, query: str) -> List[str]:
        emb = self.embedder.embed(query)
        results = self.storage.search(query, emb)
        return results
        
    def retrieve_node(self, state: WorkflowState):
        query = state["question"]
        
        results = self.perform_retrieval(query)
        
        return {"context": results}