from src.retrieval import VectorDBWrapper
from dotenv import load_dotenv
import os

load_dotenv()
vdb = VectorDBWrapper()
query = "Which company had the highest revenue in 2022?"
results = vdb.search(query, top_k=15)
print(f"Top 15 results for '{query}':")
for i, res in enumerate(results):
    print(f"{i+1}: {res[:200]}...")
