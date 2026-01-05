"""
Combined Streamlit App
- Mode A: Backend RAG (svc-rag FastAPI)  -> upload docs + chat via ONE endpoint
- Mode B: Local Ollama RAG              -> build local index (PDF/DOCX/TXT) + chat with citations

Run:
  streamlit run app.py

Env (optional):
  BACKEND_URL=http://svc-rag:8005
  RAG_ENDPOINT=/rag/chat

  OLLAMA_BASE_URL=http://ollama:11434   # in docker network; localhost if running on host
  OLLAMA_EMBED_MODEL=nomic-embed-text
  OLLAMA_CHAT_MODEL=llama3.2

  RAG_DATA_DIR=./data
  RAG_CHUNK_SIZE=1200
  RAG_CHUNK_OVERLAP=200
  RAG_TOP_K=6
"""

import os
import io
import json
import time
import uuid
import hashlib
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple, Optional

import requests
import streamlit as st

# =========================
# Optional local deps (only needed for Local mode)
# =========================
LOCAL_DEPS_OK = True
LOCAL_DEPS_ERR = ""
try:
    import numpy as np
    from pypdf import PdfReader
    import docx
except Exception as e:
    LOCAL_DEPS_OK = False
    LOCAL_DEPS_ERR = str(e)

# =========================
# App Config
# =========================
APP_TITLE = "Chat with Docs (PDF/DOCX/TXT) — Backend RAG or Local Ollama RAG"

# Backend mode
DEFAULT_BACKEND_URL = os.getenv("BACKEND_URL", "http://svc-rag:8005")
DEFAULT_ENDPOINT = os.getenv("RAG_ENDPOINT", "/rag/chat")

# Local mode (Ollama)
DATA_DIR = os.getenv("RAG_DATA_DIR", "./data")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")

CHUNK_SIZE = int(os.getenv("RAG_CHUNK_SIZE", "1200"))       # chars
CHUNK_OVERLAP = int(os.getenv("RAG_CHUNK_OVERLAP", "200"))  # chars
TOP_K = int(os.getenv("RAG_TOP_K", "6"))

os.makedirs(DATA_DIR, exist_ok=True)

# =========================
# Data structures (Local mode)
# =========================
@dataclass
class Chunk:
    text: str
    source: str   # filename
    page: str     # "p.3" หรือ "chunk-12"
    chunk_id: str # stable id


# =========================
# Shared utils
# =========================
def sha1_bytes(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()


# =========================
# Backend RAG calls
# =========================
def call_backend(
    backend_url: str,
    endpoint: str,
    question: str,
    session_id: str,
    files,
    timeout: int = 300
) -> Dict[str, Any]:
    url = backend_url.rstrip("/") + endpoint
    data = {"question": question, "session_id": session_id}

    multipart_files = []
    for f in files or []:
        multipart_files.append(
            ("files", (f.name, f.getvalue(), f.type or "application/octet-stream"))
        )

    r = requests.post(url, data=data, files=multipart_files, timeout=timeout)
    r.raise_for_status()
    return r.json()


# =========================
# Local Ollama RAG (only if deps installed)
# =========================
def ollama_health() -> Tuple[bool, str]:
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/version", timeout=4)
        if r.ok:
            return True, r.text
        return False, f"HTTP {r.status_code}"
    except Exception as e:
        return False, str(e)

def normalize(v: "np.ndarray") -> "np.ndarray":
    n = float(np.linalg.norm(v))
    return v if n == 0 else (v / n)

def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = "\n".join([line.strip() for line in text.split("\n") if line.strip()])
    if not text:
        return []

    chunks = []
    start = 0
    L = len(text)
    while start < L:
        end = min(start + chunk_size, L)
        chunks.append(text[start:end])
        if end == L:
            break
        start = max(0, end - overlap)
    return chunks

def extract_pdf(file_bytes: bytes, filename: str) -> List[Chunk]:
    reader = PdfReader(io.BytesIO(file_bytes))
    out: List[Chunk] = []
    for i, page in enumerate(reader.pages, start=1):
        txt = page.extract_text() or ""
        parts = chunk_text(txt)
        for j, part in enumerate(parts, start=1):
            cid = hashlib.sha1(f"{filename}|p{i}|{j}|{part[:50]}".encode("utf-8")).hexdigest()
            out.append(Chunk(text=part, source=filename, page=f"p.{i}", chunk_id=cid))
    return out

def extract_docx(file_bytes: bytes, filename: str) -> List[Chunk]:
    d = docx.Document(io.BytesIO(file_bytes))
    full = "\n".join([p.text for p in d.paragraphs if p.text.strip()])
    parts = chunk_text(full)
    out: List[Chunk] = []
    for j, part in enumerate(parts, start=1):
        cid = hashlib.sha1(f"{filename}|chunk{j}|{part[:50]}".encode("utf-8")).hexdigest()
        out.append(Chunk(text=part, source=filename, page=f"chunk-{j}", chunk_id=cid))
    return out

def extract_txt(file_bytes: bytes, filename: str) -> List[Chunk]:
    try:
        txt = file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        txt = file_bytes.decode("utf-16", errors="ignore")
    parts = chunk_text(txt)
    out: List[Chunk] = []
    for j, part in enumerate(parts, start=1):
        cid = hashlib.sha1(f"{filename}|chunk{j}|{part[:50]}".encode("utf-8")).hexdigest()
        out.append(Chunk(text=part, source=filename, page=f"chunk-{j}", chunk_id=cid))
    return out

def extract_any(file_bytes: bytes, filename: str) -> List[Chunk]:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return extract_pdf(file_bytes, filename)
    if lower.endswith(".docx"):
        return extract_docx(file_bytes, filename)
    if lower.endswith(".txt"):
        return extract_txt(file_bytes, filename)
    return extract_txt(file_bytes, filename)

def ollama_embed(texts: List[str]) -> "np.ndarray":
    vecs = []
    for t in texts:
        payload = {"model": EMBED_MODEL, "prompt": t}
        r = requests.post(f"{OLLAMA_BASE_URL}/api/embeddings", json=payload, timeout=120)
        r.raise_for_status()
        emb = np.array(r.json()["embedding"], dtype=np.float32)
        vecs.append(normalize(emb))
    return np.vstack(vecs) if vecs else np.zeros((0, 0), dtype=np.float32)

def ollama_chat_stream(messages: List[Dict[str, str]]):
    payload = {"model": CHAT_MODEL, "messages": messages, "stream": True}
    with requests.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload, stream=True, timeout=300) as r:
        r.raise_for_status()
        for line in r.iter_lines(decode_unicode=True):
            if not line:
                continue
            obj = json.loads(line)
            if "message" in obj and "content" in obj["message"]:
                yield obj["message"]["content"]

def index_paths(collection: str) -> Dict[str, str]:
    safe = "".join([c for c in collection if c.isalnum() or c in ("-", "_")]).strip() or "default"
    base = os.path.join(DATA_DIR, safe)
    return {"meta": base + "_meta.json", "vecs": base + "_vecs.npy"}

def load_index(collection: str) -> Tuple[List[Chunk], "np.ndarray", Dict[str, Any]]:
    p = index_paths(collection)
    if not (os.path.exists(p["meta"]) and os.path.exists(p["vecs"])):
        return [], np.zeros((0, 0), dtype=np.float32), {}
    with open(p["meta"], "r", encoding="utf-8") as f:
        meta = json.load(f)
    chunks = [Chunk(**c) for c in meta.get("chunks", [])]
    vecs = np.load(p["vecs"])
    return chunks, vecs, meta

def save_index(collection: str, chunks: List[Chunk], vecs: "np.ndarray", extra_meta: Optional[Dict[str, Any]] = None):
    p = index_paths(collection)
    meta = {
        "created_at": time.time(),
        "chunks": [c.__dict__ for c in chunks],
        "embed_model": EMBED_MODEL,
        "chat_model": CHAT_MODEL,
    }
    if extra_meta:
        meta.update(extra_meta)
    with open(p["meta"], "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    np.save(p["vecs"], vecs)

def retrieve(query: str, chunks: List[Chunk], vecs: "np.ndarray", top_k: int = TOP_K) -> List[Tuple[float, Chunk]]:
    if len(chunks) == 0 or vecs.size == 0:
        return []
    qv = ollama_embed([query])[0]
    sims = vecs @ qv  # cosine (normalized)
    idx = np.argsort(-sims)[:top_k]
    return [(float(sims[i]), chunks[int(i)]) for i in idx]

def build_prompt_context(hits: List[Tuple[float, Chunk]]) -> str:
    blocks = []
    for score, ch in hits:
        blocks.append(f"[source={ch.source} | {ch.page} | score={score:.3f}]\n{ch.text}")
    return "\n\n".join(blocks)


# =========================
# Streamlit UI
# =========================
st.set_page_config(page_title=APP_TITLE, layout="wide")
st.title(APP_TITLE)

# Session state
if "messages" not in st.session_state:
    st.session_state["messages"] = []  # list[{role, content, sources?}]
if "session_id" not in st.session_state:
    st.session_state["session_id"] = str(uuid.uuid4())

# Sidebar
with st.sidebar:
    st.header("Mode")
    mode = st.radio(
        "Choose RAG mode",
        options=["Backend (svc-rag FastAPI)", "Local (Ollama RAG)"],
        index=0
    )

    st.divider()
    st.subheader("Upload docs")
    uploads = st.file_uploader(
        "PDF / DOCX / TXT",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    st.divider()
    clear_btn = st.button("Clear Chat", use_container_width=True)

    if mode.startswith("Backend"):
        st.subheader("Backend settings")
        backend_url = st.text_input("BACKEND_URL", DEFAULT_BACKEND_URL)
        endpoint = st.text_input("Endpoint", DEFAULT_ENDPOINT)
        session_id = st.text_input("session_id", value=st.session_state["session_id"])
        st.session_state["session_id"] = session_id

        st.caption("แนวคิด: ส่งไฟล์ + คำถาม ไปที่ endpoint เดียว (backend จะ ingest หากมีไฟล์)")

        # Optional “index now” button (still uses the same endpoint)
        index_now = st.button("Index uploaded docs (same endpoint)", type="secondary", use_container_width=True)

    else:
        st.subheader("Local index settings")
        if not LOCAL_DEPS_OK:
            st.error("Local mode dependencies missing.")
            st.code(LOCAL_DEPS_ERR)
        collection = st.text_input("Collection", value="library_docs")
        st.caption(f"DATA_DIR: {DATA_DIR}")
        st.write(f"- Chunk size: {CHUNK_SIZE} chars\n- Overlap: {CHUNK_OVERLAP} chars\n- Top-K: {TOP_K}")
        build_btn = st.button("Build / Rebuild Local Index", type="primary", use_container_width=True)

# Clear chat
if clear_btn:
    st.session_state["messages"] = []

# Top status line
cols = st.columns([1, 1, 1])
with cols[0]:
    st.metric("Chat turns", value=len([m for m in st.session_state["messages"] if m["role"] == "user"]))
with cols[1]:
    st.write(f"**Mode:** {mode}")
with cols[2]:
    st.write(f"**session_id:** `{st.session_state['session_id']}`")

st.divider()

# Optional: Backend “Index now”
if mode.startswith("Backend"):
    if "backend_url" not in locals():
        backend_url = DEFAULT_BACKEND_URL
    if "endpoint" not in locals():
        endpoint = DEFAULT_ENDPOINT

    if index_now:
        if not uploads:
            st.warning("กรุณาอัปโหลดไฟล์ก่อนครับ")
        else:
            with st.spinner("Indexing via backend (same endpoint)..."):
                try:
                    resp = call_backend(
                        backend_url=backend_url,
                        endpoint=endpoint,
                        question="__INDEX__",
                        session_id=st.session_state["session_id"],
                        files=uploads
                    )
                    msg = resp.get("message") or resp.get("status") or "Indexed (check backend response)."
                    st.success(str(msg))
                    if resp:
                        with st.expander("Backend response"):
                            st.json(resp)
                except Exception as e:
                    st.error(f"Index call failed: {e}")

# Local: build index
local_chunks: List[Chunk] = []
local_vecs = None
local_meta: Dict[str, Any] = {}

if mode.startswith("Local"):
    if LOCAL_DEPS_OK:
        # Load current index
        local_chunks, local_vecs, local_meta = load_index(collection)
        c1, c2 = st.columns([1, 1])
        with c1:
            st.metric("Local chunks", value=len(local_chunks))
        with c2:
            dim = int(local_vecs.shape[1]) if (isinstance(local_vecs, np.ndarray) and local_vecs.size) else 0
            st.metric("Vector dim", value=dim)

        if build_btn:
            if not uploads:
                st.warning("กรุณาอัปโหลดไฟล์อย่างน้อย 1 ไฟล์ก่อนครับ")
            else:
                ok_health, detail = ollama_health()
                if not ok_health:
                    st.error(f"Ollama ไม่พร้อมใช้งานที่ {OLLAMA_BASE_URL}\n\nรายละเอียด: {detail}")
                else:
                    with st.status("กำลังสร้าง Local index...", expanded=True) as status:
                        all_chunks: List[Chunk] = []
                        file_hashes = []
                        for f in uploads:
                            b = f.getvalue()
                            file_hashes.append({"name": f.name, "sha1": sha1_bytes(b), "size": len(b)})
                            st.write(f"• Extract: {f.name}")
                            parts = extract_any(b, f.name)
                            st.write(f"  ↳ chunks: {len(parts)}")
                            all_chunks.extend(parts)

                        if not all_chunks:
                            status.update(label="ไม่พบข้อความในเอกสาร (PDF อาจเป็นสแกนภาพ)", state="error")
                        else:
                            st.write("• Embedding…")
                            texts = [c.text for c in all_chunks]
                            vecs = ollama_embed(texts)
                            save_index(
                                collection,
                                all_chunks,
                                vecs,
                                extra_meta={"files": file_hashes, "note": "Local index built from current uploads"}
                            )
                            status.update(
                                label=f"สำเร็จ: {len(all_chunks)} chunks ใน collection='{collection}'",
                                state="complete"
                            )
                            local_chunks, local_vecs, local_meta = load_index(collection)

# Render chat history
for m in st.session_state["messages"]:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            with st.expander("Sources"):
                st.json(m["sources"])

# Chat input
prompt = st.chat_input("พิมพ์คำถาม...")
if prompt:
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # ========== Backend mode ==========
    if mode.startswith("Backend"):
        with st.chat_message("assistant"):
            with st.spinner("Calling backend RAG..."):
                try:
                    resp = call_backend(
                        backend_url=backend_url,
                        endpoint=endpoint,
                        question=prompt,
                        session_id=st.session_state["session_id"],
                        files=uploads
                    )
                    answer = resp.get("answer") or resp.get("response") or resp.get("message") or str(resp)
                    sources = resp.get("sources") or resp.get("citations") or None

                    st.markdown(answer)
                    if sources:
                        with st.expander("Sources"):
                            st.json(sources)

                    st.session_state["messages"].append(
                        {"role": "assistant", "content": answer, "sources": sources}
                    )
                except requests.HTTPError as e:
                    st.error(f"HTTPError: {e}\n\n{getattr(e.response, 'text', '')}")
                except Exception as e:
                    st.error(f"Error: {e}")

    # ========== Local mode ==========
    else:
        if not LOCAL_DEPS_OK:
            with st.chat_message("assistant"):
                st.error("Local mode ใช้งานไม่ได้ เพราะยังไม่ติดตั้ง dependencies")
                st.code(LOCAL_DEPS_ERR)
        else:
            ok_health, detail = ollama_health()
            if not ok_health:
                with st.chat_message("assistant"):
                    st.error(f"Ollama ไม่พร้อมใช้งานที่ {OLLAMA_BASE_URL}\n\nรายละเอียด: {detail}")
            elif len(local_chunks) == 0:
                with st.chat_message("assistant"):
                    st.warning("ยังไม่มี Local index — กรุณาอัปโหลดไฟล์และกด Build / Rebuild Local Index ก่อนครับ")
            else:
                hits = retrieve(prompt, local_chunks, local_vecs, top_k=TOP_K)
                ctx = build_prompt_context(hits)

                sys = (
                    "คุณคือผู้ช่วยที่ตอบคำถามโดยอิงจาก CONTEXT เท่านั้น\n"
                    "ถ้าข้อมูลไม่พอ ให้บอกว่าไม่พบในเอกสาร และเสนอสิ่งที่ควรถามเพิ่ม\n"
                    "ต้องใส่อ้างอิงท้ายประโยค/ย่อหน้าในรูปแบบ: (source=..., page=...)\n"
                )
                user = (
                    "CONTEXT:\n"
                    f"{ctx}\n\n"
                    "QUESTION:\n"
                    f"{prompt}\n\n"
                    "INSTRUCTIONS:\n"
                    "- ตอบเป็นภาษาไทย (ถ้าคำถามไทย)\n"
                    "- สรุปให้ชัด และแนบอ้างอิงจาก CONTEXT\n"
                )
                messages = [{"role": "system", "content": sys}, {"role": "user", "content": user}]

                with st.chat_message("assistant"):
                    placeholder = st.empty()
                    acc = ""
                    try:
                        for token in ollama_chat_stream(messages):
                            acc += token
                            placeholder.markdown(acc)
                    except Exception as e:
                        st.error(f"เรียก Ollama ไม่สำเร็จ: {e}")
                    else:
                        # Append explicit Sources
                        sources_payload = []
                        if hits:
                            used = set()
                            for score, ch in hits:
                                key = (ch.source, ch.page)
                                if key not in used:
                                    sources_payload.append({"source": ch.source, "page": ch.page, "score": score})
                                    used.add(key)

                        if sources_payload:
                            acc2 = acc + "\n\n**Sources**\n" + "\n".join(
                                [f"- {s['source']} ({s['page']})" for s in sources_payload]
                            )
                            placeholder.markdown(acc2)
                            st.session_state["messages"].append(
                                {"role": "assistant", "content": acc2, "sources": sources_payload}
                            )
                        else:
                            st.session_state["messages"].append({"role": "assistant", "content": acc})
