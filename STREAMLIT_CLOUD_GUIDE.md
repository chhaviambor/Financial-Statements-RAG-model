# ☁️ Streamlit Community Cloud: Deployment Guide

Follow these simple steps to move your project from your laptop to the world!

---

### **Step 1: Save All Changes to GitHub**
1.  **Add all new files**:
    ```powershell
    git add .
    ```
2.  **Save the update**:
    ```powershell
    git commit -m "Convert to Monolithic app for Streamlit Cloud"
    ```
3.  **Push to your repo**:
    ```powershell
    git push -u origin main
    ```

### **Step 2: Connect to Streamlit Cloud**
1.  Go to [share.streamlit.io](https://share.streamlit.io) and log in with your GitHub.
2.  Click **"New app"**.
3.  **Repository**: Select your `Financial-Statements-RAG-model` repo.
4.  **Main file path**: Ensure it says `app.py`.
5.  **Deployment URL**: (Optional) Pick a custom name for your link!

### **Step 3: Add Your Secret Keys (Mandatory)**
*Streamlit Cloud cannot see your `.env` file, so we must add the keys manually.*

1.  Before clicking "Deploy," click **"Advanced settings..."**.
2.  In the **"Secrets"** box, copy and paste this EXACTLY:
    ```toml
    GROQ_API_KEY = "YOUR_ACTUAL_KEY_HERE"
    CHROMA_PERSIST_DIR = "chroma_db"
    ```
3.  Replace `YOUR_ACTUAL_KEY_HERE` with your Groq key (starting with `gsk_`).

### **Step 4: Launch!**
1.  Click **"Deploy!"**.
2.  Wait 1-2 minutes for Streamlit to install your libraries and build the "Intelligence Engine."
3.  **Victory!** Your project is now live on the internet! 💎

---

### **💡 Pro Tip:**
If the app ever shows an error on the first load, just refresh the page. The first load often triggers the "Knowledge Base Ingestion" of the 161 records, which is the heaviest task.
