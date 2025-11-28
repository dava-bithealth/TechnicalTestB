from langgraph.graph import StateGraph, END
from app.services.storage import StorageService
from app.services.embedding import EmbeddingService
from app.tools.retrieval_tool import RetrievalTools
from app.tools.answer_tool import AnswerTools
from app.schemas.models import WorkflowState

class WorkflowController:
    def __init__(self, storage_service: StorageService, embedding_service: EmbeddingService):
        self.retrieval_tools = RetrievalTools(storage_service, embedding_service)
        self.answer_tools = AnswerTools(storage_service, embedding_service)

        self.app = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(WorkflowState)
        
        # Add Nodes
        workflow.add_node("retrieve", self.retrieval_tools.retrieve_node)
        workflow.add_node("answer", self.answer_tools.answer_node)
        
        # Add Edges
        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "answer")
        workflow.add_edge("answer", END)
        
        return workflow.compile()

    def run(self, question: str):
        return self.app.invoke({"question": question})