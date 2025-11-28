from typing import List
from app.services.storage import StorageService
from app.services.embedding import EmbeddingService
from app.schemas.models import WorkflowState

class AnswerTools:
    def __init__(self, storage_service: StorageService, embedding_service: EmbeddingService):
        self.storage = storage_service
        self.embedder = embedding_service

    def generate_answer(self, context: List[str]) -> str:
        if context:
            return f"I found this: '{context[0][:100]}...'"
        return "Sorry, I don't know."

    def answer_node(self, state: WorkflowState):
        context = state["context"]
        
        answer = self.generate_answer(context)
        
        return {"answer": answer}