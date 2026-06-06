# AI System Design Mentor

A small student-portfolio project that demonstrates modern Generative AI concepts without enterprise complexity.

## What It Shows

- LLM integration with Groq free API for chat generation
- LangChain prompts, parsers, and `RunnableParallel`
- LangGraph multi-agent workflow
- RAG over uploaded PDFs
- Google Generative AI embeddings for RAG
- FAISS vector search
- Prompt engineering and structured output
- A simple React + Vite + Tailwind CSS dashboard

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Add your keys to `backend/.env`, then run:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
GOOGLE_API_KEY=your_google_api_key_here
```

Groq is used for the 5 AI agents. Google key is still used for PDF embeddings.

```bash
python app.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend port is configured in `frontend/.env`:

```env
VITE_PORT=3000
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Open `http://localhost:3000`.

## API

- `GET /health`
- `POST /upload`
- `POST /generate`

`POST /generate` returns:

```json
{
  "requirements": "",
  "architecture": "",
  "database": "",
  "scaling": "",
  "final_report": "",
  "sources": []
}
```
