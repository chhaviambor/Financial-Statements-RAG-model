import subprocess
import time
import sys
import os
import threading

def kill_port(port):
    """Kill any process running on the specified port and wait for it to release."""
    try:
        find_cmd = f"Get-NetTCPConnection -LocalPort {port} -ErrorAction SilentlyContinue"
        cmd = f"{find_cmd} | Select-Object -ExpandProperty OwningProcess | ForEach-Object {{ taskkill /F /T /PID $_ }}"
        subprocess.run(["powershell", "-Command", cmd], capture_output=True)
        
        # Wait until the port is free
        max_wait = 5
        for _ in range(max_wait):
            result = subprocess.run(["powershell", "-Command", find_cmd], capture_output=True, text=True)
            if not result.stdout.strip():
                print(f"Port {port} is now free.")
                return True
            time.sleep(1)
    except Exception as e:
        print(f"Error during port cleanup: {e}")
    return False

def start_project():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    kill_port(8001)
    kill_port(8502)
    
    print("Starting Financial RAG Project...")
    
    # 1. Start Backend
    print("\n--- Starting FastAPI Backend ---")
    backend = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.main:app", "--host", "127.0.0.1", "--port", "8001"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # Start log streaming immediately to see errors
    def stream_logs(pipe):
        try:
            for line in iter(pipe.readline, ''):
                if line:
                    print(f"| [Backend] {line.strip()}")
            pipe.close()
        except:
            pass

    log_thread = threading.Thread(target=stream_logs, args=(backend.stdout,), daemon=True)
    log_thread.start()

    # Active wait for backend readiness
    print("Waiting for Intelligence Engine to initialize...")
    max_retries = 60 # Increased to 60 seconds
    ready = False
    for i in range(max_retries):
        if backend.poll() is not None:
            print("Backend process crashed during startup. See logs above.")
            return

        try:
            import requests
            resp = requests.get("http://127.0.0.1:8001/stats", timeout=1)
            if resp.status_code == 200:
                print("Backend Intelligence Engine is READY!")
                ready = True
                break
        except Exception:
            pass
        
        time.sleep(1)
        if i % 10 == 0 and i > 0:
            print(f"Still warming up... ({i}s)")

    if not ready:
        print("Backend failed to start in time. Check logs above.")
        backend.terminate()
        return

    # 2. Start Frontend
    print("\n--- Starting Streamlit Frontend ---")
    # Streamlit output is redirected to NULL for the main terminal unless we want to see it too
    frontend = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", "8502"])
    
    print("\nSystem is running!")
    print("Backend Status Interface: http://127.0.0.1:8001/stats")
    print("Frontend UI: http://127.0.0.1:8502")
    print("\nPress Ctrl+C in this terminal to stop both services.")

    try:
        while True:
            time.sleep(2)
            if backend.poll() is not None:
                print("\nBackend process stopped unexpectedly!")
                break
            if frontend.poll() is not None:
                print("Frontend process stopped unexpectedly.")
                break
    except KeyboardInterrupt:
        print("\nStopping project...")
    finally:
        backend.terminate()
        frontend.terminate()
        print("Services stopped.")

if __name__ == "__main__":
    start_project()
