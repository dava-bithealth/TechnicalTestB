from typing import List
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance
from app.core.config import env

class StorageService:
    def __init__(self, qdrant_url: str, collection_name: str):
        self.use_qdrant = False
        self.memory_docs = []
        self.client = None
        self.qdrant_url = qdrant_url
        self.collection_name = collection_name

        self._initialize_qdrant_client()

    def _initialize_qdrant_client(self):
        try:
            self.client = QdrantClient(url=self.qdrant_url)
            collections = self.client.get_collections()
            if self.collection_name not in [col.name for col in collections.collections]:
                self.client.recreate_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=env.VECTOR_SIZE, distance=Distance.COSINE)
                )

            self.use_qdrant = True
            print("[StorageService] Connected to Qdrant.")
        except Exception as e:
            print(f"[StorageService] Qdrant not available. Falling back to in-memory list. ({e})")
            self.use_qdrant = False

    def check_connection(self) -> bool:
        if self.use_qdrant and self.client:
            try:
                self.client.get_collections()
                return True
            except Exception as e:
                print(f"[StorageService] Connection check failed: {e}")
                return False
        return False

    def ensure_collection(self):
        if self.use_qdrant:
            collections = self.client.get_collections()
            if self.collection_name not in [col.name for col in collections.collections]:
                print(f"[StorageService] Collection '{self.collection_name}' re-created by ensure_collection.")
                self.client.recreate_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=env.VECTOR_SIZE, distance=Distance.COSINE)
                )

    def add_document(self, text: str, vector: List[float]) -> int:
        doc_id = len(self.memory_docs) 
        
        if self.use_qdrant:
            doc_id = self.client.count(self.collection_name, exact=True).count + 1
            payload = {"text": text}
            self.client.upsert(
                collection_name=self.collection_name,
                points=[PointStruct(id=doc_id, vector=vector, payload=payload)]
            )
        else:
            self.memory_docs.append(text)
            
        return doc_id

    def search(self, query_text: str, query_vector: List[float], limit: int = 2) -> List[str]:
        results = []

        if self.use_qdrant:
            hits = self.client.query_points(
                collection_name=self.collection_name, 
                query=query_vector, 
                limit=limit
            )
            results = [hit.payload["text"] for hit in hits.points]
        else:
            for doc in self.memory_docs:
                if query_text.lower() in doc.lower():
                    results.append(doc)
            
            if not results and self.memory_docs:
                results = [self.memory_docs[0]]

        return results
        
    def get_status(self) -> dict:
        qdrant_count = 0
        if self.use_qdrant:
            try:
                qdrant_count = self.client.count(self.collection_name, exact=True).count
            except Exception as e:
                print(f"[StorageService] Failed to get count: {e}")
                qdrant_count = -1 
                
        return {
            "type": "Qdrant" if self.use_qdrant else "Memory",
            "count": qdrant_count if self.use_qdrant else len(self.memory_docs)
        }