# Smart Crop Advisory - Starter Prototype

This repository contains a hackathon-ready starter prototype of the Smart Crop Advisory System.
It includes a FastAPI backend, simple ML stubs, demo frontend, and a Dockerfile.

## Quick start

### 1. Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
