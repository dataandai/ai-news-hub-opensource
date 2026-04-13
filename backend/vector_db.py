import os
from qdrant_client import QdrantClient
from qdrant_client.http import models
from fastembed import TextEmbedding
from typing import List, Dict, Any

# Initialize Qdrant client
# Using the service name 'qdrant' from docker-compose
QDRANT_HOST = os.getenv("QDRANT_HOST", "qdrant")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
COLLECTION_NAME = "ai_news_articles"

class VectorDB:
    def __init__(self):
        self.client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
        self.embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        self._ensure_collection()

    def _ensure_collection(self):
        """Create collection if it doesn't exist"""
        try:
            collections = self.client.get_collections()
            exists = any(c.name == COLLECTION_NAME for c in collections.collections)
            
            if not exists:
                print(f"Creating Qdrant collection: {COLLECTION_NAME}")
                self.client.create_collection(
                    collection_name=COLLECTION_NAME,
                    vectors_config=models.VectorParams(
                        size=384,  # Size for BAAI/bge-small-en-v1.5
                        distance=models.Distance.COSINE
                    )
                )
        except Exception as e:
            print(f"⚠️ Error checking/creating Qdrant collection: {e}")

    def upsert_article(self, article_id: int, title: str, content: str, metadata: Dict[str, Any]):
        """Generate embedding and save to Qdrant"""
        try:
            # Create a rich text representation for embedding
            text_to_embed = f"{title}\n\n{content}"
            
            # Generate embedding
            embeddings = list(self.embedding_model.embed([text_to_embed]))
            vector = embeddings[0].tolist()
            
            # Upsert
            self.client.upsert(
                collection_name=COLLECTION_NAME,
                points=[
                    models.PointStruct(
                        id=article_id,
                        vector=vector,
                        payload={
                            "title": title,
                            "content": content[:500],  # Store snippet
                            **metadata
                        }
                    )
                ]
            )
            print(f"✅ Article {article_id} vectorized and saved to Qdrant")
            return str(article_id)
            
        except Exception as e:
            print(f"❌ Error upserting to Qdrant: {e}")
            return None

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for similar articles using semantic similarity"""
        try:
            # Generate query embedding
            embeddings = list(self.embedding_model.embed([query]))
            query_vector = embeddings[0].tolist()
            
            # Search - using the correct Qdrant API method
            results = self.client.query_points(
                collection_name=COLLECTION_NAME,
                query=query_vector,
                limit=limit
            ).points
            
            return [
                {
                    "id": hit.id,
                    "score": hit.score,
                    "payload": hit.payload
                }
                for hit in results
            ]
            
        except Exception as e:
            print(f"❌ Vector search error: {e}")
            import traceback
            traceback.print_exc()
            return []

# Singleton instance
# We'll initialize this lazily in main.py to avoid startup issues if Qdrant isn't ready
vector_db = None

def get_vector_db():
    global vector_db
    if vector_db is None:
        try:
            vector_db = VectorDB()
        except Exception as e:
            print(f"⚠️ Failed to initialize VectorDB: {e}")
            return None
    return vector_db
