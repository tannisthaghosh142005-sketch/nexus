import subprocess, sys, os
from pathlib import Path

if __name__ == "__main__":
    frontend = Path(__file__).parent / "frontend" / "dashboard.py"
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(frontend)])
