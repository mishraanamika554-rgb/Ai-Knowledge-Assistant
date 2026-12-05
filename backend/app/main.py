from __future__ import annotations

import csv, hashlib, io, json, os, re, shutil, sqlite3, subprocess, sys, time
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import requests
from docx import Document
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from openpyxl import Workbook, load_workbook
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


class Settings(BaseSettings):
    database_url: str = "sqlite:///./assistant.db"
    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3306
    mysql_user: str = "assistant"
    mysql_password: str = "Anamika@21"
    mysql_database: str = "ai_knowledge_assistant"
    llm_provider: str = "mock"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2:3b"
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    frontend_origin: str = "http://localhost:5174"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
app = FastAPI(title="AI Knowledge Assistant", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin, "http://localhost:5174"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


class Database:
    def __init__(self, connection: Any, mysql: bool = False): self.connection, self.mysql = connection, mysql
    def execute(self, query: str, params: tuple = ()):
        if self.mysql:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query.replace("?", "%s"), params)
            return cursor
        return self.connection.execute(query, params)
    def commit(self): self.connection.commit()


def db() -> Database:
    # MySQL is the production path; SQLite keeps the demo runnable without a service.
    if settings.database_url.startswith("mysql"):
        try:
            import mysql.connector
            return Database(mysql.connector.connect(host=settings.mysql_host, port=settings.mysql_port, user=settings.mysql_user, password=settings.mysql_password, database=settings.mysql_database), True)
        except Exception:
            pass
    path = ROOT / "backend" / "assistant.db"
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS chat_sessions (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, domain_tag TEXT, total_tokens INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS chat_messages (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER, role TEXT, content TEXT, citations_json TEXT, tokens_used INTEGER DEFAULT 0, cache_hit INTEGER DEFAULT 0, cache_reason TEXT, latency_ms INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS uploaded_files (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER, filename TEXT, file_type TEXT, file_size INTEGER, extracted_text_preview TEXT, document_hash TEXT, chunk_count INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS query_cache (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER, document_hash TEXT, query_normalized TEXT, response_text TEXT, citations_json TEXT, hit_count INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(session_id, document_hash, query_normalized));
    CREATE TABLE IF NOT EXISTS eval_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER, message_id INTEGER, query_text TEXT, retrieved_chunk_ids TEXT, latency_ms INTEGER, citation_coverage REAL, tokens_used INTEGER, cache_hit INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    return Database(conn)


def normalize(q: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", q.lower())).strip()


def word_stems(words: set[str]) -> set[str]:
    stems = set(words)
    for word in words:
        if word.endswith("ies") and len(word) > 4: stems.add(word[:-3] + "y")
        elif word.endswith("es") and len(word) > 4: stems.add(word[:-2])
        elif word.endswith("s") and len(word) > 3: stems.add(word[:-1])
    return stems


def estimate_tokens(text: str) -> int:
    return max(1, int(len(re.findall(r"\w+|[^\w\s]", text)) * 1.25))


def similar_query(a: str, b: str) -> bool:
    left, right = set(a.split()), set(b.split())
    if not left or not right: return False
    return len(left & right) / max(1, len(left | right)) >= 0.72


def load_chunks() -> list[dict[str, Any]]:
    p = DATA / "chunks.json"
    if not p.exists(): return []
    chunks = json.loads(p.read_text(encoding="utf-8"))
    # Answers are grounded only in the Markdown knowledge base.
    return [c for c in chunks if Path(str(c.get("source", ""))).suffix.lower() == ".md"]


SEARCH_STOPWORDS = {"a", "an", "and", "about", "are", "be", "for", "how", "is", "of", "on", "the", "to", "what", "who", "with"}


def person_question_subject(query: str) -> set[str]:
    match = re.match(r"^\s*(?:who is|who are|tell me about)\s+(.+?)\s*[?!.]*\s*$", query, re.IGNORECASE)
    if not match: return set()
    return word_stems(set(re.findall(r"[a-z0-9]+", match.group(1).lower())) - SEARCH_STOPWORDS)


def retrieve(query: str, domain: str = "All", limit: int = 5) -> list[dict[str, Any]]:
    terms = set(re.findall(r"[a-z0-9]+", query.lower())) - SEARCH_STOPWORDS
    normalized_query = normalize(query)
    if normalized_query in {"hi", "hello", "hey", "good morning", "good afternoon", "good evening", "how are you", "how are you doing", "how do you feel"}:
        return []
    person_subject = person_question_subject(query)
    scored = []
    for c in load_chunks():
        text_terms = word_stems(set(re.findall(r"[a-z0-9]+", str(c.get("text", "")).lower())))
        metadata_terms = word_stems(set(re.findall(r"[a-z0-9]+", f"{c.get('domain','')} {c.get('title','')}".lower())))
        search_terms = word_stems(terms)
        section = str(c.get("section", ""))
        section_terms = word_stems(set(re.findall(r"[a-z0-9]+", section.lower())) - SEARCH_STOPWORDS)
        if person_subject and not person_subject <= section_terms:
            continue
        term_overlap = search_terms & (text_terms | metadata_terms | section_terms)
        if search_terms and not term_overlap and normalized_query not in normalize(section) and normalized_query not in normalize(str(c.get("text", ""))):
            continue
        score = len(search_terms & text_terms) / max(1, len(search_terms))
        score += 0.35 * len(search_terms & metadata_terms)
        if section != "Document" and search_terms and search_terms <= section_terms:
            score += 4.0
        if normalized_query and normalized_query in normalize(section):
            score += 5.0
        if section != "Document":
            score += 3.0 * SequenceMatcher(None, normalized_query, normalize(section)).ratio()
        if normalized_query and normalized_query in normalize(str(c.get("text", ""))):
            score += 6.0
        if domain != "All" and c.get("domain") != domain: score *= 0.35
        if score: scored.append((score, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [{**c, "relevance": round(score, 3)} for score, c in scored[:limit]]


def extract_file(filename: str, content: bytes) -> str:
    ext = Path(filename).suffix.lower()
    if ext in {".md", ".txt", ".log", ".json", ".yaml", ".yml"}:
        return content.decode("utf-8-sig", errors="replace")
    if ext == ".docx":
        doc = Document(io.BytesIO(content)); return "\n".join(p.text for p in doc.paragraphs)
    if ext == ".csv":
        rows = csv.reader(io.StringIO(content.decode("utf-8-sig", errors="replace")))
        return "\n".join(" | ".join(cell.strip() for cell in row) for row in rows)
    if ext == ".xlsx":
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        parts = []
        for sheet in workbook.worksheets:
            parts.append(f"Sheet: {sheet.title}")
            for row in sheet.iter_rows(values_only=True):
                values = [str(value).strip() for value in row if value is not None]
                if values: parts.append(" | ".join(values))
        return "\n".join(parts)
    if ext == ".xls":
        try:
            import xlrd
            workbook = xlrd.open_workbook(file_contents=content)
            return "\n".join("Sheet: " + sheet.name + "\n" + "\n".join(" | ".join(str(v) for v in row) for row in sheet.get_rows()) for sheet in workbook.sheets())
        except Exception as exc:
            raise ValueError("Legacy .xls files require the xlrd package") from exc
    if ext == ".xml":
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", content.decode("utf-8", errors="ignore")))
    if ext == ".pdf":
        try:
            import fitz
            return "\n".join(page.get_text() for page in fitz.open(stream=content, filetype="pdf"))
        except Exception: return "PDF text extraction is unavailable; install PyMuPDF."
    if ext in {".png", ".jpg", ".jpeg"}:
        try:
            from PIL import Image
            image = Image.open(io.BytesIO(content))
            try:
                import pytesseract
                return f"Image {image.width}x{image.height}. OCR: {pytesseract.image_to_string(image)}"
            except Exception: return f"Image {image.width}x{image.height}. OCR is unavailable; visual metadata retained."
        except Exception: return "Image attachment; metadata extraction unavailable."
    # Keep every uploaded file even when this installation cannot extract its
    # contents. Text-based formats above and the existing rich-file extractors
    # remain fully searchable; binary files still have a durable data-folder copy.
    return f"Uploaded file: {filename}. Content extraction is unavailable for this file type."


def file_chunks(text: str, filename: str, document_hash: str) -> list[dict[str, Any]]:
    words = text.split(); out = []
    for i in range(0, max(1, len(words)), 180):
        part = " ".join(words[i:i + 180])
        out.append({"id": f"upload-{document_hash[:8]}-{i//180+1}", "title": filename, "domain": "Uploaded file", "text": part, "source": filename, "page": i // 180 + 1, "tag": "attachment"})
    return out


def rank_uploaded_chunks(query: str, chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    terms = word_stems(set(re.findall(r"[a-z0-9]+", query.lower())) - SEARCH_STOPWORDS)
    if not terms: return chunks
    ranked = []
    normalized_query = normalize(query)
    for chunk in chunks:
        text = str(chunk.get("text", ""))
        text_terms = word_stems(set(re.findall(r"[a-z0-9]+", text.lower())))
        score = len(terms & text_terms) / max(1, len(terms))
        if normalized_query and normalized_query in normalize(text): score += 2.0
        ranked.append(({**chunk, "relevance": round(score, 3)}, score))
    ranked.sort(key=lambda item: item[1], reverse=True)
    return [chunk for chunk, _ in ranked]


def citations(chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    result = []
    for c in chunks:
        text = c.get("text", "")
        links = list(dict.fromkeys(re.findall(r"https?://[^\s)\]}>]+", text)))
        result.append({"chunk_id": c.get("id"), "source": c.get("source", c.get("title")), "section": c.get("section", c.get("title")), "page": c.get("page"), "tag": c.get("tag", c.get("domain")), "relevance": c.get("relevance", 0), "excerpt": text[:240], "links": links})
    return result


def systematic_answer(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) < 500 or re.search(r"(^|\n)#{1,3}\s", text): return text
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
    return "### Answer\n\n" + "\n".join(f"- {sentence}" for sentence in sentences)


def generate_answer(query: str, chunks: list[dict[str, Any]]) -> str:
    normalized_query = normalize(query)
    if re.fullmatch(r"(?:hi|hello|hey|good morning|good afternoon|good evening)", normalized_query):
        if normalized_query == "good morning": return "Good morning! How can I help you?"
        if normalized_query == "good afternoon": return "Good afternoon! How can I help you?"
        if normalized_query == "good evening": return "Good evening! How can I help you?"
        return "Hello! How can I help you?"
    if re.fullmatch(r"(?:how are you|how are you doing|how do you feel)", normalized_query):
        return "I'm doing well, thank you! How can I help you today?"
    context = "\n\n".join(f"[{c.get('source', c.get('title'))}] {c.get('text','')[:700]}" for c in chunks)
    # For FAQ-style Markdown, preserve the complete source answer exactly from
    # the matched question until the next question. This is the most reliable
    # behavior for the four maintained knowledge documents.
    source_chunk = next((c for c in chunks if str(c.get("section", "")).strip().lower() != "document"), None)
    if source_chunk and source_chunk.get("tag") in {"366pi", "FloCard", "AI", "API Testing"}:
        raw = str(source_chunk.get("text", "")).strip()
        raw = re.sub(r"^\s*(?:Q\d+\.|\d+\.)\s*[^?]+\?\s*Answer:\s*", "", raw, count=1, flags=re.IGNORECASE)
        if raw:
            return systematic_answer(raw)

    provider = settings.llm_provider.lower()
    if provider == "ollama":
        try:
            r = requests.post(f"{settings.ollama_base_url}/api/generate", json={"model": settings.ollama_model, "prompt": f"Answer using only this context.\n{context}\nQuestion: {query}", "stream": False}, timeout=30); r.raise_for_status(); return systematic_answer(r.json().get("response", ""))
        except Exception: pass
    if provider == "openai_compatible" and settings.llm_api_key:
        try:
            r = requests.post(f"{settings.llm_base_url}/chat/completions", headers={"Authorization": f"Bearer {settings.llm_api_key}"}, json={"model": settings.llm_model, "messages": [{"role":"system","content":"Answer only from provided context."},{"role":"user","content":f"Context:\n{context}\nQuestion: {query}"}]}, timeout=30); r.raise_for_status(); return systematic_answer(r.json()["choices"][0]["message"]["content"])
        except Exception: pass
    if not chunks:
        if person_question_subject(query): return "I don't have any information about this person."
        return "I don't have any information or knowledge regarding this question."

    summary_request = bool(re.search(r"\b(summary|summarize|overview|key points)\b", query.lower()))
    query_terms = set(re.findall(r"[a-z0-9]+", query.lower())) - SEARCH_STOPWORDS
    grounded = []
    selected_chunks = chunks[:3] if summary_request and chunks[0].get("tag") == "attachment" else chunks[:1]
    for chunk in selected_chunks:
        raw_text = str(chunk.get("text", ""))
        source_stem = Path(str(chunk.get("source", ""))).stem
        heading = re.sub(r"^\d+-", "", source_stem).replace("-", " ")
        raw_text = re.sub(rf"^#+\s*{re.escape(heading)}\s*", "", raw_text, flags=re.IGNORECASE)
        raw_text = re.sub(r"^\s*(?:(?:\d+\.|Q\d+\.)\s+)?[^?]+\?\s*(?:Answer:\s*)?", "", raw_text, flags=re.IGNORECASE)
        text = re.sub(r"\s+", " ", raw_text).strip()
        sentences = re.split(r"(?<=[.!?])\s+", text)
        relevant = [sentence for sentence in sentences if query_terms & set(re.findall(r"[a-z0-9]+", sentence.lower()))]
        excerpt = " ".join((relevant or sentences)[:8 if summary_request else 2]).strip()
        if excerpt:
            grounded.append(excerpt)
    return systematic_answer("\n\n".join(grounded)) or "I don't have any information or knowledge regarding this question."


class ChatIn(BaseModel): title: str = "New conversation"; domain_tag: str = "All"
class ChatTitleIn(BaseModel): title: str
class AskIn(BaseModel): session_id: int; question: str; domain_tag: str = "All"


@app.get("/api/health")
def health(): return {"status": "ok", "provider": settings.llm_provider, "chunks": len(load_chunks())}

@app.post("/api/chats")
def create_chat(payload: ChatIn):
    c = db(); cur = c.execute("INSERT INTO chat_sessions(title,domain_tag) VALUES(?,?)", (payload.title, payload.domain_tag)); c.commit(); return {"id": cur.lastrowid, "title": payload.title, "domain_tag": payload.domain_tag, "total_tokens": 0, "messages": []}

@app.get("/api/chats")
def chats():
    c = db(); rows = [dict(x) for x in c.execute("SELECT * FROM chat_sessions ORDER BY updated_at DESC, id DESC").fetchall()]
    for row in rows:
        if row["title"] == "New conversation":
            first = c.execute("SELECT content FROM chat_messages WHERE session_id=? AND role='user' ORDER BY id LIMIT 1", (row["id"],)).fetchone()
            if first and first["content"].strip():
                title = re.sub(r"\s+", " ", first["content"]).strip()[:80]
                c.execute("UPDATE chat_sessions SET title=? WHERE id=?", (title, row["id"]))
                row["title"] = title
    c.commit(); return rows

@app.patch("/api/chats/{session_id}")
def update_chat(session_id: int, payload: ChatTitleIn):
    title = re.sub(r"\s+", " ", payload.title).strip()[:80]
    if not title: raise HTTPException(400, "Chat title cannot be empty")
    c = db(); cur = c.execute("UPDATE chat_sessions SET title=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (title, session_id)); c.commit()
    if cur.rowcount == 0: raise HTTPException(404, "Chat not found")
    return {"id": session_id, "title": title}

@app.get("/api/chats/{session_id}")
def chat(session_id: int):
    c = db(); row = c.execute("SELECT * FROM chat_sessions WHERE id=?", (session_id,)).fetchone()
    if not row: raise HTTPException(404, "Chat not found")
    result = dict(row); result["messages"] = [dict(x) for x in c.execute("SELECT * FROM chat_messages WHERE session_id=? ORDER BY id", (session_id,)).fetchall()]; result["files"] = [{**dict(x), "open_url": f"/api/uploads/{session_id}/{x['id']}"} for x in c.execute("SELECT id,filename,file_type,chunk_count,created_at FROM uploaded_files WHERE session_id=?", (session_id,)).fetchall()]; return result

@app.delete("/api/chats/{session_id}")
def delete_chat(session_id: int):
    c = db(); c.execute("DELETE FROM chat_sessions WHERE id=?", (session_id,)); c.commit(); return {"deleted": True}

@app.post("/api/upload")
async def upload(session_id: int, file: UploadFile = File(...)):
    raw = await file.read(); ext = Path(file.filename or "").suffix.lower()
    if not file.filename: raise HTTPException(400, "A filename is required")
    try:
        text = extract_file(file.filename or "upload", raw)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    h = hashlib.sha256(raw).hexdigest(); chunks = file_chunks(text, file.filename, h)
    upload_dir = DATA / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(file.filename).name)
    stored_path = upload_dir / f"{h[:12]}-{safe_name}"
    stored_path.write_bytes(raw)
    c = db(); c.execute("INSERT INTO uploaded_files(session_id,filename,file_type,file_size,extracted_text_preview,document_hash,chunk_count) VALUES(?,?,?,?,?,?,?)", (session_id, file.filename, file.content_type or ext, len(raw), text, h, len(chunks))); c.commit()
    # Markdown uploads become part of the same knowledge index immediately.
    if ext == ".md":
        try:
            subprocess.run([sys.executable, str(ROOT / "scripts" / "ingest.py")], cwd=ROOT, capture_output=True, text=True, timeout=60, check=True)
            c.execute("DELETE FROM query_cache"); c.commit()
        except (OSError, subprocess.SubprocessError) as exc:
            raise HTTPException(500, f"Uploaded, but Markdown indexing failed: {exc}") from exc
    auto_answer = generate_answer(f"Summarize the uploaded document {file.filename}", chunks[:3])
    return {"filename": file.filename, "stored_path": str(stored_path.relative_to(ROOT)), "document_hash": h, "chunk_count": len(chunks), "preview": text[:500], "auto_answer": auto_answer}

@app.get("/api/uploads/{session_id}/{upload_id}")
def open_upload(session_id: int, upload_id: int):
    c = db(); row = c.execute("SELECT filename,document_hash FROM uploaded_files WHERE id=? AND session_id=?", (upload_id, session_id)).fetchone()
    if not row: raise HTTPException(404, "Uploaded document not found")
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(row["filename"]).name)
    path = DATA / "uploads" / f"{row['document_hash'][:12]}-{safe_name}"
    if not path.is_file(): raise HTTPException(404, "Uploaded document file is missing")
    return FileResponse(path, filename=row["filename"], content_disposition_type="inline")

@app.post("/api/ask")
def ask(payload: AskIn):
    started = time.perf_counter(); c = db(); session = c.execute("SELECT * FROM chat_sessions WHERE id=?", (payload.session_id,)).fetchone()
    if not session: raise HTTPException(404, "Chat not found")
    qn = "grounded-v3:" + normalize(payload.question); file_row = c.execute("SELECT document_hash FROM uploaded_files WHERE session_id=? ORDER BY id DESC LIMIT 1", (payload.session_id,)).fetchone(); doc_hash = file_row["document_hash"] if file_row else None
    cached = c.execute("SELECT * FROM query_cache WHERE session_id=? AND ((document_hash=? ) OR (document_hash IS NULL AND ? IS NULL)) AND query_normalized=?", (payload.session_id, doc_hash, doc_hash, qn)).fetchone()
    if not cached:
        # A high-overlap repeat in the same chat/context is a cache hit as well.
        for candidate in c.execute("SELECT * FROM query_cache WHERE session_id=? AND ((document_hash=? ) OR (document_hash IS NULL AND ? IS NULL))", (payload.session_id, doc_hash, doc_hash)).fetchall():
            if similar_query(qn, candidate["query_normalized"]): cached = candidate; break
    cache_hit = cached is not None; chunks = retrieve(payload.question, payload.domain_tag)
    if doc_hash:
        uploaded = c.execute("SELECT filename,extracted_text_preview,document_hash FROM uploaded_files WHERE session_id=? ORDER BY id DESC LIMIT 1", (payload.session_id,)).fetchone()
        if uploaded:
            uploaded_chunks = file_chunks(uploaded["extracted_text_preview"], uploaded["filename"], doc_hash)
            chunks = rank_uploaded_chunks(payload.question, uploaded_chunks) + chunks
    if cache_hit: answer, cit, tokens, reason = cached["response_text"], json.loads(cached["citations_json"] or "[]"), 0, "Same Chat / Same Document / Cached Query"
    else: answer = generate_answer(payload.question, chunks); cit = citations(chunks); tokens, reason = estimate_tokens(payload.question + answer), "Fresh generation"
    latency = int((time.perf_counter() - started) * 1000)
    c.execute("INSERT INTO chat_messages(session_id,role,content,citations_json,tokens_used,cache_hit,cache_reason,latency_ms) VALUES(?,?,?,?,?,?,?,?)", (payload.session_id, "user", payload.question, "[]", 0, 0, None, latency)); cur = c.execute("INSERT INTO chat_messages(session_id,role,content,citations_json,tokens_used,cache_hit,cache_reason,latency_ms) VALUES(?,?,?,?,?,?,?,?)", (payload.session_id, "assistant", answer, json.dumps(cit), tokens, cache_hit, reason, latency)); mid = cur.lastrowid
    if cache_hit: c.execute("UPDATE query_cache SET hit_count=hit_count+1 WHERE id=?", (cached["id"],))
    else: c.execute("INSERT INTO query_cache(session_id,document_hash,query_normalized,response_text,citations_json) VALUES(?,?,?,?,?)", (payload.session_id, doc_hash, qn, answer, json.dumps(cit)))
    c.execute("UPDATE chat_sessions SET total_tokens=total_tokens+?,updated_at=CURRENT_TIMESTAMP WHERE id=?", (tokens, payload.session_id)); c.execute("INSERT INTO eval_logs(session_id,message_id,query_text,retrieved_chunk_ids,latency_ms,citation_coverage,tokens_used,cache_hit) VALUES(?,?,?,?,?,?,?,?)", (payload.session_id, mid, payload.question, json.dumps([x.get("chunk_id") for x in cit]), latency, 1.0 if cit else 0.0, tokens, cache_hit)); c.commit()
    return {"message_id": mid, "answer": answer, "citations": cit, "tokens_used": tokens, "cache_hit": cache_hit, "cache_reason": reason, "latency_ms": latency, "retrieved_chunk_ids": [x.get("chunk_id") for x in cit]}


@app.put("/api/chats/{session_id}/messages/{message_id}")
def edit_message(session_id: int, message_id: int, payload: AskIn):
    c = db(); user_row = c.execute("SELECT * FROM chat_messages WHERE id=? AND session_id=? AND role='user'", (message_id, session_id)).fetchone()
    if not user_row: raise HTTPException(404, "Question not found")
    assistant_row = c.execute("SELECT * FROM chat_messages WHERE session_id=? AND role='assistant' AND id>? ORDER BY id LIMIT 1", (session_id, message_id)).fetchone()
    if not assistant_row: raise HTTPException(404, "Answer not found")
    started = time.perf_counter(); file_row = c.execute("SELECT document_hash FROM uploaded_files WHERE session_id=? ORDER BY id DESC LIMIT 1", (session_id,)).fetchone(); doc_hash = file_row["document_hash"] if file_row else None
    chunks = retrieve(payload.question, payload.domain_tag)
    if doc_hash:
        uploaded = c.execute("SELECT filename,extracted_text_preview,document_hash FROM uploaded_files WHERE session_id=? ORDER BY id DESC LIMIT 1", (session_id,)).fetchone()
        if uploaded: chunks = rank_uploaded_chunks(payload.question, file_chunks(uploaded["extracted_text_preview"], uploaded["filename"], doc_hash)) + chunks
    answer = generate_answer(payload.question, chunks); cit = citations(chunks); tokens = estimate_tokens(payload.question + answer); latency = int((time.perf_counter() - started) * 1000)
    c.execute("UPDATE chat_messages SET content=? WHERE id=?", (payload.question, message_id))
    first_user = c.execute("SELECT id FROM chat_messages WHERE session_id=? AND role='user' ORDER BY id LIMIT 1", (session_id,)).fetchone()
    if first_user and first_user["id"] == message_id:
        title = re.sub(r"\s+", " ", payload.question).strip()[:80] or "New conversation"
        c.execute("UPDATE chat_sessions SET title=? WHERE id=?", (title, session_id))
    c.execute("UPDATE chat_messages SET content=?, citations_json=?, tokens_used=?, cache_hit=0, cache_reason=?, latency_ms=? WHERE id=?", (answer, json.dumps(cit), tokens, "Edited question", latency, assistant_row["id"]))
    c.execute("DELETE FROM eval_logs WHERE message_id=?", (assistant_row["id"],))
    c.execute("INSERT INTO eval_logs(session_id,message_id,query_text,retrieved_chunk_ids,latency_ms,citation_coverage,tokens_used,cache_hit) VALUES(?,?,?,?,?,?,?,?)", (session_id, assistant_row["id"], payload.question, json.dumps([x.get("chunk_id") for x in cit]), latency, 1.0 if cit else 0.0, tokens, 0))
    c.execute("DELETE FROM query_cache WHERE session_id=?", (session_id,)); c.execute("UPDATE chat_sessions SET total_tokens=total_tokens+?,updated_at=CURRENT_TIMESTAMP WHERE id=?", (tokens - (assistant_row["tokens_used"] or 0), session_id)); c.commit()
    return {"message_id": assistant_row["id"], "answer": answer, "citations": cit, "tokens_used": tokens, "cache_hit": False, "cache_reason": "Edited question", "latency_ms": latency}

@app.post("/api/reindex")
def reindex():
    ingest_script = ROOT / "scripts" / "ingest.py"
    try:
        result = subprocess.run([sys.executable, str(ingest_script)], cwd=ROOT, capture_output=True, text=True, timeout=60, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise HTTPException(500, f"Knowledge re-index failed: {exc}") from exc
    c = db(); c.execute("DELETE FROM query_cache"); c.commit()
    return {"status": "ready", "chunk_count": len(load_chunks()), "message": result.stdout.strip() or "Knowledge index refreshed; cached answers cleared"}

def export_file(session_id: int, kind: str):
    c = db(); session = c.execute("SELECT title FROM chat_sessions WHERE id=?", (session_id,)).fetchone()
    if not session: raise HTTPException(404, "Chat not found")
    rows = c.execute("SELECT role,content,tokens_used,cache_hit,created_at FROM chat_messages WHERE session_id=? ORDER BY id", (session_id,)).fetchall()
    if kind == "docx":
        doc = Document(); doc.add_heading(session["title"] or "AI Knowledge Assistant Export", 0)
        for r in rows: doc.add_heading(r["role"].title(), level=2); doc.add_paragraph(r["content"])
        out = io.BytesIO(); doc.save(out); media, name = "application/vnd.openxmlformats-officedocument.wordprocessingml.document", f"chat-{session_id}.docx"
    else:
        wb = Workbook(); ws = wb.active; ws.append(["Role", "Content", "Tokens", "Cached", "Created"])
        for r in rows: ws.append(list(r))
        out = io.BytesIO(); wb.save(out); media, name = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", f"chat-{session_id}.xlsx"
    out.seek(0); return StreamingResponse(out, media_type=media, headers={"Content-Disposition": f"attachment; filename={name}"})

@app.get("/api/export/docx/{session_id}")
def export_docx(session_id: int): return export_file(session_id, "docx")
@app.get("/api/export/xlsx/{session_id}")
def export_xlsx(session_id: int): return export_file(session_id, "xlsx")

@app.get("/api/metrics")
def metrics():
    c = db(); row = c.execute("SELECT COUNT(chat_messages.id) messages, COALESCE(SUM(chat_messages.tokens_used),0) tokens, COALESCE(AVG(chat_messages.latency_ms),0) latency, COALESCE(AVG(eval_logs.citation_coverage),0) citation_coverage FROM chat_messages LEFT JOIN eval_logs ON chat_messages.id=eval_logs.message_id WHERE chat_messages.role='assistant'").fetchone(); return dict(row)
