import uvicorn
import sys
import os

# Ensure the parent directory (project root) is on the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
if __name__ == "__main__":
    uvicorn.run("src.api.server:app", host="0.0.0.0", port=8000)
