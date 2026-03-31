# 💎 FinQuery AI: Advanced Financial RAG Assistant

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://financial-statements-rag-model-wizrr3ia64r4xhnq3cjjlp.streamlit.app/)

**FinQuery AI** is a production-grade Financial Intelligence Engine powered by **Retrieval-Augmented Generation (RAG)**. It allows users to perform high-fidelity analysis on corporate financial statements (SEC filings) using the latest in Large Language Model (LLM) technology.

### 🚀 [Live Demo: Explore FinQuery AI](https://financial-statements-rag-model-wizrr3ia64r4xhnq3cjjlp.streamlit.app/)

---

## 🔥 Key Features
- **Semantic Intelligence**: Uses `all-MiniLM-L6-v2` embeddings to perform multi-year comparative analysis (2021-2023).
- **High-Performance LLM**: Integrated with **Groq Llama 3.1 8B** for near-instant response times.
- **Glassmorphism UI**: A premium, interactive dashboard with real-time "Thinking Steps" and an "Analysis Hub."
- **Financial Guardrails**: Built-in heuristics to ensure responses stay strictly within the domain of corporate finance.
- **Context Transparency**: Every answer includes a collapsible "Analysis Context" section, showing the exact data blocks used for generation.

## 🛠️ Tech Stack
- **Frontend/Monolith**: [Streamlit](https://streamlit.io/)
- **Vector Database**: [ChromaDB](https://www.trychroma.com/)
- **LLM Engine**: [Groq](https://groq.com/) (Llama-3.1-8b-instant)
- **Data Ingestion**: Pandas & CSV Processing
- **Styling**: Custom CSS (Inter Font, Dark Mode, Glassmorphism)

---

## ⚡ Quick Start (Local Setup)

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/chhaviambor/Financial-Statements-RAG-model.git
    cd Financial-Statements-RAG-model
    ```

2.  **Environment Setup**:
    Create a `.env` file and add your Groq API Key:
    ```env
    GROQ_API_KEY="your_gsk_key_here"
    CHROMA_PERSIST_DIR="chroma_db"
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the App**:
    ```bash
    streamlit run app.py
    ```

---

## 📂 Project Structure
- `app.py`: Main Monolithic application (Frontend + Intelligence).
- `src/`: Core logic modules (Ingestion, Retrieval, LLM, Guardrails).
- `data/`: Financial Statement datasets (CSV).
- `chroma_db/`: Local persistent vector storage.

---

## 🛡️ License & Disclaimer
This project is for educational and analysis purposes only. All financial data is sourced from publicly available filings of Alphabet (Google), Apple, and Microsoft.

---

### **Created with 💎 by [Chhavi Ambor](https://github.com/chhaviambor)**
