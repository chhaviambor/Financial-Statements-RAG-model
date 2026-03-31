import chromadb
import logging
from typing import List, Dict, Any
from chromadb.config import Settings
import os

from src.embedding import EmbeddingModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorDBWrapper:
    def __init__(self, persist_directory: str = None, collection_name: str = "financial_rag"):
        # Configure ChromaDB to persist data locally
        # Default to "chroma_db" but allow override via CHROMA_PERSIST_DIR env var
        self.persist_directory = persist_directory or os.getenv("CHROMA_PERSIST_DIR", "chroma_db")
        self.collection_name = collection_name
        
        # Ensure directory exists
        os.makedirs(self.persist_directory, exist_ok=True)
        
        # Initialize chroma client
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        self.embedding_model = EmbeddingModel()
        
        # We manually compute embeddings via sentence-transformers and pass them 
        # so we set embedding_function to None to avoid defaults
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"} # Use cosine similarity
        )
        logger.info(f"Initialized ChromaDB collection: {self.collection_name} at {self.persist_directory}")

    def add_documents(self, documents: List[Dict[str, Any]], batch_size: int = 100):
        """
        Takes a list of document dicts with keys: 'id', 'page_content', 'metadata'
        Processes and inserts them into Chroma in batches.
        """
        total_docs = len(documents)
        logger.info(f"Adding {total_docs} documents to ChromaDB...")

        for i in range(0, total_docs, batch_size):
            batch = documents[i: i + batch_size]
            
            ids = [doc["id"] for doc in batch]
            texts = [doc["page_content"] for doc in batch]
            metadatas = [doc["metadata"] for doc in batch]
            
            # Generate embeddings
            embeddings = self.embedding_model.generate_embeddings(texts)
            
            # Add to collection
            self.collection.add(
                ids=ids,
                documents=texts,
                metadatas=metadatas,
                embeddings=embeddings
            )
            logger.info(f"Processed batch {i} to {i + len(batch)}")
            
        logger.info("Finished adding documents to ChromaDB.")

    def search(self, query: str, top_k: int = 15) -> List[str]:
        """
        Generate embedding for the query and search in ChromaDB.
        Returns top_k most relevant document strings.
        """
        query_embedding = self.embedding_model.generate_embeddings([query])[0]
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        # results["documents"][0] is the list of matches for the first (and only) query
        if not results["documents"]:
            return []
            
        return results["documents"][0]
