# 🧪 Local Test Guide (Monolithic Mode)

You can now run the **entire project** with just one simple command. You no longer need to start a separate backend server!

### **1. The One-Command Run:**
Open your terminal in the `project` folder and run:
```powershell
streamlit run app.py
```

### **2. What to Verify:**
1.  **Wait for Initialization**: On the first run, it will say "Initializing Intelligence Engine" in the sidebar. This is normal as it loads the AI models.
2.  **Check Records**: The sidebar should show **161 Records** once the data is ingested.
3.  **Ask a Question**: Type something like: *"What was Microsoft's Revenue in 2023?"*
4.  **Confirm Sources**: Click "View Analysis Context" to see the extracted data blocks.

---

### **Why this is better:**
- **Zero Port Conflicts**: No more `[Errno 10048]` errors because we aren't using Port 8001.
- **Fast Startup**: The UI and the Intelligence Engine start together.
- **Cloud Ready**: This is exactly how the app will run on Streamlit Community Cloud.

**If this works locally, you are 100% ready to deploy!** 🚀
