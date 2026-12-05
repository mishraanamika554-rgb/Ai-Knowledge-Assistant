# AI Knowledge Assistant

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
cd frontend
npm install
npm run dev
```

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
