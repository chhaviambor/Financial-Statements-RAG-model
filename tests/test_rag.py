import os
import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.guardrails import check_guardrails
from dotenv import load_dotenv

# Load for testing
load_dotenv()

import time

@pytest.fixture(scope="module")
def client():
    # Using the context manager ensures startup events run (ingestion)
    with TestClient(app) as c:
        yield c

@pytest.fixture(autouse=True)
def slow_down_tests():
    # Adding a small delay between tests to avoid hitting Groq's free tier rate limits
    yield
    time.sleep(2) # 2 seconds between tests

@pytest.fixture(scope="module", autouse=True)
def setup_db(client):
    # Ensure data is ingested before running tests
    # Note: src/main.py also has auto-ingestion on startup if count is 0
    # but we trigger it here just in case.
    client.post("/ingest")
    yield

# --- 1. Guardrail Unit Tests ---
def test_guardrail_non_finance():
    query = "What is the capital of France?"
    result = check_guardrails(query)
    # New strategy: allow broader queries but rely on LLM for final enforcement
    assert result is None

def test_guardrail_invalid_query():
    query = "hi"
    result = check_guardrails(query)
    assert result is not None
    assert "valid question" in result.lower()

def test_guardrail_valid_finance():
    query = "What was the revenue of Apple in 2022?"
    result = check_guardrails(query)
    assert result is None

# --- 2. Endpoint Integration Tests ---
@pytest.mark.skipif(not os.getenv("GROQ_API_KEY"), reason="Missing GROQ_API_KEY")
class TestRAGPipeline:
    
    def test_basic_query_highest_revenue(self, client):
        response = client.post("/chat", json={"query": "Which company had the highest revenue in 2022?"})
        assert response.status_code == 200
        data = response.json()
        assert len(data["sources"]) > 0
        assert "i do not have enough information" not in data["answer"].lower()

    def test_comparison_query(self, client):
        response = client.post("/chat", json={"query": "Compare the profit of Microsoft and Google in 2021."})
        assert response.status_code == 200
        data = response.json()
        assert len(data["sources"]) > 0

    def test_trend_query(self, client):
        response = client.post("/chat", json={"query": "What is the revenue trend for Amazon from 2018 to 2022?"})
        assert response.status_code == 200
        data = response.json()
        assert len(data["sources"]) > 0

    def test_edge_case_missing_data(self, client):
        response = client.post("/chat", json={"query": "What was the revenue of non-existent company XYZ in 1999?"})
        assert response.status_code == 200
        data = response.json()
        assert "do not have enough information" in data["answer"].lower()

    def test_guardrail_api_rejection(self, client):
        response = client.post("/chat", json={"query": "Give me a recipe for chocolate cake."})
        assert response.status_code == 200
        data = response.json()
        # Since it passes the pre-retrieval guardrail now, it will be rejected by the LLM
        # (or potentially have 0 sources if no matches found)
        assert any(msg in data["answer"].lower() for msg in ["outside my domain", "enough information"])

    def test_ambiguous_query_missing_year(self, client):
        response = client.post("/chat", json={"query": "What was the revenue of Apple?"})
        assert response.status_code == 200
        data = response.json()
        print(f"DEBUG ANSWER: {data['answer']}")
        assert len(data["sources"]) > 0
        assert any(year in data["answer"] for year in ["2022", "2021", "2020"])

    def test_ambiguous_query_missing_company(self, client):
        response = client.post("/chat", json={"query": "What was the revenue in 2022?"})
        assert response.status_code == 200
        data = response.json()
        assert len(data["sources"]) > 0
        assert any(company in data["answer"].upper() for company in ["AAPL", "MSFT", "GOOG"])

    def test_missing_input_empty_string(self, client):
        response = client.post("/chat", json={"query": ""})
        assert response.status_code == 200
        data = response.json()
        assert "provide a valid question" in data["answer"].lower()

    def test_missing_input_whitespace(self, client):
        response = client.post("/chat", json={"query": "   "})
        assert response.status_code == 200
        data = response.json()
        assert "provide a valid question" in data["answer"].lower()

    def test_realistic_conflicting_context(self, client):
        response = client.post("/chat", json={"query": "What was the income of Microsoft in 2022?"})
        assert response.status_code == 200
        data = response.json()
        # MSFT 2022 Net Income: 72738.
        assert "72,738" in data["answer"] or "72738" in data["answer"]
