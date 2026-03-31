from sentence_transformers import SentenceTransformer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmbeddingModel:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        logger.info(f"Loading embedding model {model_name}...")
        self.model = SentenceTransformer(model_name)
        logger.info(f"Embedding model {model_name} loaded successfully.")
    
    def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        # sentence-transformers encodes batches natively and efficiently
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return embeddings.tolist()
