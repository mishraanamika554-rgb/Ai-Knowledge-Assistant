# AI Knowledge Assistant

<<<<<<< HEAD
<<<<<<< HEAD
Full-stack GPT-style knowledge assistant for 366pi, FloCard, AI, API Testing, policies, FAQs, SOPs, and technical guides.

## Stack

- Backend: FastAPI, Pydantic, MySQL (`mysql-connector-python`) with SQLite fallback for a zero-setup demo
- Retrieval: deterministic local lexical search, optional `sentence-transformers` + FAISS/Chroma
- LLM: Ollama when available, configurable OpenAI-compatible provider, and a grounded mock fallback
- Frontend: React + Vite + TypeScript
- Attachments: DOCX, XML, PDF, PNG/JPEG with optional OCR

## 1. MySQL Workbench

Create a database and run [`schema.sql`](./schema.sql) in MySQL Workbench. The schema uses InnoDB, utf8mb4, foreign keys, and indexes.

```sql
CREATE DATABASE ai_knowledge_assistant CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 2. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Git Bash optional image OCR install:

```bash
./.venv/Scripts/python.exe -m pip install pytesseract
```

Edit `.env` with MySQL credentials. Set `DATABASE_URL=sqlite:///./assistant.db` for a local fallback if MySQL is not running. Then:

```powershell
python ..\scripts\synth_data.py
python ..\scripts\ingest.py
uvicorn app.main:app --reload
```

Swagger is available at `http://localhost:8000/docs`.

## 3. Frontend

```powershell
=======
=======
>>>>>>> 55a9d7e7189d1b6ca27e1f9f1f9f2fe7cf7fa871
## Overview
A full-stack AI-powered Knowledge Assistant designed to help users retrieve information from internal documentation, technical guides, FAQs, policies, and product-related knowledge.

The application uses a Retrieval-Augmented Generation (RAG) approach to retrieve relevant information and generate context-based answers with source citations.

## Key Features

- **AI Chat Interface:** Ask questions and receive context-based answers.
- **Document Upload:** Upload and process PDF, DOCX, CSV, XLSX, XML, Markdown, and text files.
- **Knowledge Retrieval:** Retrieve relevant information from indexed documents.
- **Source Citations:** Display document sources, sections, and relevant excerpts.
- **Chat History:** Create, manage, and revisit previous conversations.
- **Re-index Knowledge:** Refresh the knowledge base when new documents are added.
- **Token Estimation:** Estimate tokens used for questions and generated responses.
- **Response Caching:** Cache repeated queries within the same chat and document context.
- **Metrics Dashboard:** Track messages, token usage, response latency, and citation coverage.
- **Export Functionality:** Export conversations into Word (DOCX) and Excel (XLSX) formats.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API development |
| React | Frontend development |
| TypeScript | Frontend programming |
| Vite | Frontend development server |
| MySQL | Database management |
| SQLite | Local database fallback |
| RAG | Knowledge retrieval |
| Ollama / OpenAI-compatible API | Optional LLM integration |
| OpenPyXL | Excel export |
| Python-docx | Word export |

## Knowledge Domains

The knowledge base includes documentation related to:

- 366PI
- FloCard
- AI Knowledge Assistant
- API Testing

## Project Structure

```text
ai-assistant/
│
├── backend/
│   ├── app/
│   │   └── main.py
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   └── styles.css
│   ├── package.json
│   └── vite.config.ts
│
├── data/
│   ├── 366pi/
│   ├── FloCard/
│   ├── AI/
│   ├── API Testing/
│   ├── uploads/
│   └── chunks.json
│
├── scripts/
│   ├── ingest.py
│   └── synth_data.py
│
├── schema.sql
└── README.md
```

## Setup & Installation

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the environment:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure database and LLM settings using a `.env` file.

### 2. Database Setup

Create the MySQL database and execute:

```text
schema.sql
```

SQLite can also be used as a local fallback.

### 3. Generate and Index Knowledge

From the project root:

```bash
python scripts/synth_data.py
python scripts/ingest.py
```

### 4. Start Backend

From the backend directory:

```bash
uvicorn app.main:app --reload
```

Backend API: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

### 5. Start Frontend

Open another terminal:

```bash
<<<<<<< HEAD
>>>>>>> 55a9d7e7189d1b6ca27e1f9f1f9f2fe7cf7fa871
=======
>>>>>>> 55a9d7e7189d1b6ca27e1f9f1f9f2fe7cf7fa871
cd frontend
npm install
npm run dev
```

<<<<<<< HEAD
<<<<<<< HEAD
Open `http://localhost:5173`. The Vite proxy forwards `/api` to FastAPI.

## 4. Test the important paths

1. Create a chat and use the starter prompts for each domain.
2. Upload `.docx`, `.pdf`, `.csv`, `.xlsx`, `.xls`, `.xml`, `.png`, or `.jpg` from the composer.
3. Ask a document-specific question and expand citations.
4. Ask the exact question again: the response is served from `query_cache`, shows `0 tokens · Cached / Same Context`, and increments cache hit count.
5. Use the chat menu to export DOCX/XLSX.
6. Use “Re-index knowledge” after changing files in `data/`.

## Configuration

See `backend/.env.example`. `LLM_PROVIDER=mock` is safe for a fully local demo. `ollama` uses `OLLAMA_BASE_URL` and `OLLAMA_MODEL`; `openai_compatible` uses `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL`.

The mock provider is intentionally grounded: it summarizes retrieved excerpts and returns citations, so the complete UI/API flow can be evaluated before connecting an LLM.
=======
=======
>>>>>>> 55a9d7e7189d1b6ca27e1f9f1f9f2fe7cf7fa871
Frontend: `http://localhost:5173`

## Important API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Check application health |
| `/api/chats` | GET / POST | Retrieve or create chats |
| `/api/ask` | POST | Ask questions |
| `/api/upload` | POST | Upload documents |
| `/api/reindex` | POST | Re-index knowledge |
| `/api/metrics` | GET | Retrieve application metrics |
| `/api/export/docx/{session_id}` | GET | Export Word document |
| `/api/export/xlsx/{session_id}` | GET | Export Excel document |

## Learning Outcomes

- Understanding RAG architecture and knowledge retrieval.
- Implementing FastAPI endpoints.
- Connecting frontend and backend using REST APIs.
- Document processing and knowledge indexing.
- Implementing source citations and token estimation.
- Managing chat history and response caching.
- Building metrics and export functionality.
- Understanding database integration and AI application workflows.

---

**Project:** AI Knowledge Assistant  
**Architecture:** Full-Stack Application with RAG  
**Backend:** Python & FastAPI  
**Frontend:** React & TypeScript  
**Database:** MySQL / SQLite
<<<<<<< HEAD
>>>>>>> 55a9d7e7189d1b6ca27e1f9f1f9f2fe7cf7fa871
=======
>>>>>>> 55a9d7e7189d1b6ca27e1f9f1f9f2fe7cf7fa871
