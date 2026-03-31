from src.retrieval import VectorDBWrapper
from src.llm import LLMEngine
from dotenv import load_dotenv
import os

load_dotenv()
vdb = VectorDBWrapper()
llm = LLMEngine()
query = "What was the revenue of Apple?"
results = vdb.search(query, top_k=15)
answer = llm.generate_response(query, results)
print(f"Query: {query}")
print(f"Answer: {answer}")
