# Tailor Resume

A Streamlit + FastAPI application that evaluates a resume against a job description and generates a tailored resume draft.

## Features
- Upload a resume PDF
- Paste a job description
- View ATS compatibility score
- See matching and missing keywords
- Generate a tailored resume summary based on the job match

## Run locally

### 1) Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Start the FastAPI backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4) Start the Streamlit frontend

```bash
streamlit run streamlit_app.py
```

## Project structure

- `backend/main.py` - FastAPI backend logic
- `streamlit_app.py` - Streamlit frontend
- `requirements.txt` - Python dependencies
