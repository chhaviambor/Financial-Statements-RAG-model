import os
# Force pure-python implementation of protobuf to avoid descriptor errors on Python 3.14
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

import streamlit as st
import time
import pandas as pd
import os
from dotenv import load_dotenv

# Import RAG Logic Directly
from src.ingestion import DataIngestor
from src.retrieval import VectorDBWrapper
from src.llm import LLMEngine
from src.guardrails import check_guardrails

# 1. Initialization and Environment
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="FinQuery | Cloud Native Assistant",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Reusable Intelligence Resources
@st.cache_resource(show_spinner=False)
def initialize_engine():
    """
    Initialize the AI Backend logic once and share it across the app session.
    """
    try:
        vdb = VectorDBWrapper()
        llm = LLMEngine()
        
        # Auto-ingest if empty (critical for fresh cloud deploys)
        count = vdb.collection.count()
        if count == 0:
            data_path = os.path.join(os.getcwd(), "data", "Financial Statements.csv")
            if os.path.exists(data_path):
                ingestor = DataIngestor(data_path)
                docs = ingestor.process()
                vdb.add_documents(docs)
        
        return vdb, llm
    except Exception as e:
        st.error(f"Failed to initialize Intelligence Engine: {e}")
        return None, None

# 3. Premium Custom CSS
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #0f172a;
        color: #f1f5f9;
    }

    [data-testid="stSidebar"] {
        background-color: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    .main-header {
        font-size: 2.5rem;
        font-weight: 800;
        background: -webkit-linear-gradient(#38bdf8, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }

    .sub-header {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }

    .stat-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        padding: 1rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }

    .stat-label {
        font-size: 0.8rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05rem;
    }

    .stat-value {
        font-size: 1.4rem;
        font-weight: 600;
        color: #38bdf8;
    }

    .source-box {
        background: rgba(56, 189, 248, 0.05);
        border-left: 3px solid #38bdf8;
        padding: 0.8rem;
        margin-bottom: 0.5rem;
        border-radius: 4px;
        font-size: 0.9rem;
    }
    </style>
""", unsafe_allow_html=True)

# Start Intelligence Engine
vdb, llm = initialize_engine()

# 4. Sidebar - Analysis Hub
with st.sidebar:
    st.markdown("<h2 style='color: #38bdf8;'>💎 Analysis Hub</h2>", unsafe_allow_html=True)
    st.divider()

    # System Monitoring
    st.markdown("<p class='stat-label'>Engine Health</p>", unsafe_allow_html=True)
    
    if vdb:
        try:
            doc_count = vdb.collection.count()
            status = "Healthy"
        except:
            doc_count, status = 0, "Error"
    else:
        doc_count, status = 0, "Initializing"

    st.markdown(f"""
        <div class='stat-card'>
            <p class='stat-label'>Knowledge Base</p>
            <p class='stat-value'>{doc_count} Records</p>
        </div>
        <div class='stat-card'>
            <p class='stat-label'>Engine Status</p>
            <p class='stat-value' style='color: {"#10b981" if status=="Healthy" else "#ef4444"};'>{status}</p>
        </div>
        <div class='stat-card'>
            <p class='stat-label'>Active Model</p>
            <p class='stat-value' style='font-size: 1rem;'>llama-3.1-8b-instant</p>
        </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.info("💡 **Ready**: Ask about specific metrics like 'Operating Margin' or 'D/E Ratio'.")

# 5. Main Interface
st.markdown("<h1 class='main-header'>FinQuery AI</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-header'>Corporate Intelligence Engine (Monolithic Mode)</p>", unsafe_allow_html=True)

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Conversation History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("🔍 View Analysis Context"):
                for src in message["sources"]:
                    st.markdown(f"<div class='source-box'>{src}</div>", unsafe_allow_html=True)

# 6. Interactive Chat Input
if prompt := st.chat_input("Analyze financial data..."):
    # User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Assistant Thinking & Execution
    with st.chat_message("assistant"):
        status_placeholder = st.empty()
        
        with status_placeholder.status("⚙️ Processing Data Locally...", expanded=True) as s:
            st.write("🔍 Identifying entities...")
            
            # Step 1: Guardrails
            error_msg = check_guardrails(prompt)
            if error_msg:
                answer, sources = error_msg, []
                s.update(label="⚠️ Query Blocked", state="error", expanded=False)
            else:
                st.write("📖 Querying Vector Database...")
                if not vdb or not llm:
                    answer, sources = "The Intelligence Engine is still warming up. Please wait 10 seconds and try again.", []
                    s.update(label="❌ System Warming Up", state="error", expanded=False)
                else:
                    # Step 2: Retrieve
                    sources = vdb.search(query=prompt, top_k=15)
                    
                    if not sources:
                        answer = "I don't have enough data on that specific company or year."
                        s.update(label="ℹ️ No Data Found", state="complete", expanded=False)
                    else:
                        st.write("🧠 Thinking...")
                        # Step 3: LLM Generation
                        answer = llm.generate_response(query=prompt, context_docs=sources)
                        s.update(label="✅ Analysis Complete", state="complete", expanded=False)

        # Clear status and show final answer
        status_placeholder.empty()
        st.markdown(answer)
        
        if sources:
            with st.expander("🔍 View Analysis Context"):
                for src in sources:
                    st.markdown(f"<div class='source-box'>{src}</div>", unsafe_allow_html=True)

        # Update Session State
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources
        })
