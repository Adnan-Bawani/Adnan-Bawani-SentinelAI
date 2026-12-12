"""
SentinelAI - Single Entrypoint Platform Launcher
Launches the FastAPI backend serving both the REST API and the React Cyber-SOC dashboard on port 8000.
"""

import os
import sys
import uvicorn

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

def main():
    print("=" * 80)
    print("SENTINELAI: AUTONOMOUS PREDICTIVE CYBER DEFENSE PLATFORM")
    print("=" * 80)
    print("Starting SentinelAI Server...")
    print(" - Cyber-SOC Dashboard: http://127.0.0.1:8000")
    print(" - Interactive API Docs: http://127.0.0.1:8000/docs")
    print(" - Default Administrator: admin / Admin@1234")
    print("=" * 80)
    
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)

if __name__ == "__main__":
    main()
