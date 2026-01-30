#!/usr/bin/env python
"""
Banking System Starter - Run both backend and frontend
Usage: python start.py
"""

import subprocess
import time
import os
import sys
import webbrowser
from pathlib import Path

def main():
    # Get project root
    project_root = Path(__file__).parent
    backend_path = project_root / "backend"
    frontend_path = project_root / "frontend"
    
    print("\n" + "="*60)
    print("  Banking System - Starting Backend & Frontend")
    print("="*60 + "\n")
    
    # Check folders exist
    if not backend_path.exists():
        print("ERROR: backend folder not found!")
        sys.exit(1)
    if not frontend_path.exists():
        print("ERROR: frontend folder not found!")
        sys.exit(1)
    
    try:
        # Start Backend
        print("[1/2] Starting Backend on port 5000...")
        backend_process = subprocess.Popen(
            [sys.executable, "run.py"],
            cwd=str(backend_path),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print("      ✓ Backend process started (PID: {})".format(backend_process.pid))
        
        # Wait for backend to start
        time.sleep(3)
        
        # Start Frontend
        print("[2/2] Starting Frontend on port 3000...")
        if sys.platform == "win32":
            frontend_process = subprocess.Popen(
                ["npm", "start"],
                cwd=str(frontend_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True
            )
        else:
            frontend_process = subprocess.Popen(
                ["npm", "start"],
                cwd=str(frontend_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
        print("      ✓ Frontend process started (PID: {})".format(frontend_process.pid))
        
        print("\n" + "="*60)
        print("  System Starting...")
        print("="*60)
        print("  Backend:  http://localhost:5000")
        print("  Frontend: http://localhost:3000")
        print("\n  Waiting for servers to start (30 seconds)...")
        print("="*60 + "\n")
        
        # Wait for servers
        time.sleep(30)
        
        # Open browser
        print("Opening browser...")
        webbrowser.open("http://localhost:3000")
        
        print("\n" + "="*60)
        print("  ✓ Banking System is running!")
        print("  ✓ Browser opening to http://localhost:3000")
        print("  ✓ Press Ctrl+C to stop")
        print("="*60 + "\n")
        
        # Keep processes running
        backend_process.wait()
        frontend_process.wait()
        
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        backend_process.terminate()
        frontend_process.terminate()
        print("✓ All processes terminated")
        sys.exit(0)
    except Exception as e:
        print(f"ERROR: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
