import subprocess
import os
import time
import signal
import sys

def run_command(command, cwd=None):
    print(f"🚀 Running: {command}")
    result = subprocess.run(command, shell=True, cwd=cwd)
    if result.returncode != 0:
        print(f"❌ Error executing: {command}")
        return False
    return True

def kill_process_on_port(port):
    try:
        # Find PID on port
        pid = subprocess.check_output(f"lsof -t -i:{port}", shell=True).decode().strip()
        if pid:
            print(f"🛑 Stopping existing process on port {port} (PID: {pid})...")
            os.kill(int(pid), signal.SIGTERM)
            time.sleep(2) # Wait for port to clear
    except subprocess.CalledProcessError:
        # No process found on port, which is fine
        pass

def main():
    print("--- 🌌 Nexus Analytics Pipeline Orchestrator ---")
    
    # 1. Stop the API to release DuckDB lock
    kill_process_on_port(3001)

    # 2. Ingest Data (Python)
    if not run_command("python3 generate_data.py"):
        sys.exit(1)

    # 3. Transform Data (dbt)
    if not run_command("dbt run", cwd="my_dbt_project"):
        sys.exit(1)

    # 4. Restart the API
    print("✨ Pipeline Complete! Restarting API...")
    subprocess.Popen(["node", "api.js"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    print("\n✅ Success! Your dashboard is now updated with fresh data.")
    print("🔗 View it at: http://localhost:3000")

if __name__ == "__main__":
    main()
