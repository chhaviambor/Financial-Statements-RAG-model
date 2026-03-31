# 💎 FinQuery AI: Production & Deployment Guide

This guide provides everything you need to run the Financial RAG system in a stable, professional environment—whether on your local machine or in the cloud.

---

## 🏠 1. Local Execution (Desktop/Laptop)

We have created an automated launcher that handles port cleanup and service synchronization.

### **The "One-Click" Command:**
Open your terminal in the project directory and run:
```powershell
python run.py
```

### **What happens?**
1.  **Port Cleanup**: The script automatically kills any old, hanging processes on Ports **8001** and **8502**.
2.  **Intelligence Sync**: It launches the FastAPI backend and waits for the model to warm up. 
3.  **Automatic Launch**: Once the backend signals `READY`, the Streamlit UI opens in your browser at `http://localhost:8502`.

---

## ☁️ 2. Cloud Deployment (Railway)

The project is pre-configured for [Railway](https://railway.app) via the `Procfile` and `deploy.sh` script.

### **Step-by-Step Deployment:**

1.  **Upload to GitHub**:
    - Push your `project` folder to a private or public GitHub repository.
2.  **Connect to Railway**:
    - Go to [Railway Dashboard](https://railway.app/dashboard).
    - Click **"New Project"** -> **"Deploy from GitHub repo"**.
    - Select your repository.
3.  **Configure Environment Variables**:
    - In your Railway project, go to the **Variables** tab.
    - Add `GROQ_API_KEY`: Paste your actual Groq API key here.
4.  **Database Persistence (Optional but Recommended)**:
    - To keep your 161 financial records between deployments without re-ingesting:
        - Add a **Volume** to your service in the Railway dashboard.
        - Set the mount path to `/app/chroma_db`.
        - Set the environment variable `CHROMA_PERSIST_DIR` to `/app/chroma_db`.

---

## 🛡️ 3. Performance & Stability Notes

> [!IMPORTANT]
> **No Connection Hangs**: We have shifted the production ports to **8001** and **8502**. This avoids the persistent "Connecting..." hang issue common on port 8000.

> [!TIP]
> **Lazy Loading**: The backend starts instantly. If the UI says "Initializing," just wait a few seconds—the `run.py` script and the frontend caching together will ensure the system becomes "Healthy" automatically once the model is in memory.

---

## 🛠️ Summary of Production Files
- `run.py`: The high-stability local launcher.
- `deploy.sh`: The Linux entrypoint for Railway.
- `Procfile`: Tells Railway how to run the unified service.
- `requirements.txt`: Contains all necessary production libraries (FastAPI, Streamlit, Groq, etc.).
  
**You are now ready to launch! 🎉**
