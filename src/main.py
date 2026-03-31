from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from typing import List
import os

from src.ingestion import DataIngestor
from src.retrieval import VectorDBWrapper
from src.llm import LLMEngine
from src.guardrails import check_guardrails
from dotenv import load_dotenv

# Load environment variables (GROQ_API_KEY, CHROMA_PERSIST_DIR)
load_dotenv()

app = FastAPI(title="Financial RAG API", version="1.0.0")

# Lazy Initializers for Components
_vdb = None
_llm = None

def get_vdb():
    global _vdb
    if _vdb is None:
        try:
            _vdb = VectorDBWrapper()
        except Exception as e:
            print(f"CRITICAL ERROR: Failed to initialize VectorDB: {e}")
            return None
    return _vdb

def get_llm():
    global _llm
    if _llm is None:
        try:
            _llm = LLMEngine()
        except Exception as e:
            print(f"CRITICAL ERROR: Failed to initialize LLM: {e}")
            return None
    return _llm

class QueryRequest(BaseModel):
    query: str
    top_k: int = 15

class QueryResponse(BaseModel):
    answer: str
    sources: List[str]

@app.on_event("startup")
async def startup_event():
    vdb = get_vdb()
    if vdb is None:
        print("Skipping auto-ingestion because VectorDB failed to init.")
        return
        
    # Attempt automatic ingestion on startup if collection is empty
    count = vdb.collection.count()
    if count == 0:
        data_path = os.path.join(os.path.dirname(__file__), "..", "data", "Financial Statements.csv")
        try:
            ingestor = DataIngestor(data_path)
            docs = ingestor.process()
            vdb.add_documents(docs)
            print(f"Ingested {len(docs)} records into ChromaDB on startup.")
        except Exception as e:
            print(f"Skipping auto-ingestion: {e}")

@app.post("/chat", response_model=QueryResponse)
async def chat_endpoint(request: QueryRequest):
    vdb = get_vdb()
    llm = get_llm()
    
    if vdb is None or llm is None:
        raise HTTPException(status_code=503, detail="System not fully initialized. Check logs.")
        
    # 1. Check Guardrails
    error_msg = check_guardrails(request.query)
    if error_msg:
        return QueryResponse(answer=error_msg, sources=[])
    
    # 2. Retrieve Context
    try:
        context_docs = vdb.search(query=request.query, top_k=request.top_k)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    # 3. Generate Answer
    if not context_docs:
        return QueryResponse(
            answer="I do not have enough information to answer this.", 
            sources=[]
        )
        
    answer = llm.generate_response(query=request.query, context_docs=context_docs)
    
    return QueryResponse(answer=answer, sources=context_docs)

@app.post("/ingest")
async def ingest_endpoint():
    """Manual trigger to re-ingest data."""
    vdb = get_vdb()
    if vdb is None:
        raise HTTPException(status_code=503, detail="VectorDB not initialized.")
        
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "Financial Statements.csv")
    try:
        ingestor = DataIngestor(data_path)
        docs = ingestor.process()
        vdb.add_documents(docs)
        return {"status": "success", "message": f"Ingested {len(docs)} documents"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    """Return collection statistics."""
    vdb = get_vdb()
    if vdb is None:
        return {"document_count": 0, "status": "Initializing", "message": "VectorDB is warming up..."}
        
    try:
        count = vdb.collection.count()
        return {
            "document_count": count,
            "status": "Healthy",
            "model": "llama-3.1-8b-instant",
            "provider": "Groq (Free Tier)"
        }
    except Exception as e:
        return {"document_count": 0, "status": "Error", "message": str(e)}
