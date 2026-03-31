#!/bin/bash

# Production Deployment Entrypoint for Railway
# 1. Start Backend (Internal Port 8001)
echo "--- Starting Production Backend (FastAPI) ---"
python -m uvicorn src.main:app --host 0.0.0.0 --port 8001 &

# Wait for backend initialization
echo "Waiting for Intelligence Engine to initialize..."
sleep 15

# 2. Start Frontend (External Port from Railway $PORT)
echo "--- Starting Production Frontend (Streamlit) ---"
# Note: $PORT is provided by Railway
streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true
