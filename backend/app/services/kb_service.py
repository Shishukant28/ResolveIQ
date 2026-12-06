"""
Knowledge Base Document Ingestion Service (Module 6).
"""
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple
from ..ai_engine.pipeline import preprocess_text
from ..database.session import execute_insert, get_db_connection

def extract_pages_from_file(file_path: Path) -> List[Tuple[int, str]]:
    ext = file_path.suffix.lower()
    if ext == ".txt":
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        return [(1, text)]
    elif ext == ".docx":
        import docx
        doc = docx.Document(str(file_path))
        paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return [(1, "\n\n".join(paras))]
    elif ext == ".pdf":
        import pypdf
        reader = pypdf.PdfReader(str(file_path))
        pages = []
        for idx, page in enumerate(reader.pages):
            txt = (page.extract_text() or "").strip()
            if txt:
                pages.append((idx + 1, txt))
        return pages or [(1, "PDF Document")]
    else:
        raise ValueError(f"Unsupported knowledge base document type: {ext}")

def chunk_document_pages(pages: List[Tuple[int, str]]) -> List[Dict[str, Any]]:
    chunks = []
    chunk_idx = 0
    for page_num, page_text in pages:
        sections = [s.strip() for s in page_text.split("\n\n") if s.strip()]
        for sec in sections:
            lines = [ln.strip() for ln in sec.split("\n") if ln.strip()]
            if not lines:
                continue
            header = lines[0][:90] if len(lines) > 1 and len(lines[0]) < 90 else f"Section {chunk_idx + 1}"
            body = "\n".join(lines[1:]) if len(lines) > 1 and len(lines[0]) < 90 else "\n".join(lines)
            if len(body) < 25:
                body = sec
            prep = preprocess_text(body)
            keywords = list(dict.fromkeys(prep["lemmas"]))[:15]
            chunks.append({
                "chunk_index": chunk_idx,
                "page_number": page_num,
                "section_title": header,
                "content": body,
                "token_count": max(1, len(prep["tokens"])),
                "keywords_json": json.dumps(keywords),
            })
            chunk_idx += 1
    return chunks

def ingest_knowledge_document(
    doc_code: str,
    title: str,
    category: str,
    file_path: Path,
    uploaded_by: int = 1,
    version: str = "1.0",
) -> int:
    pages = extract_pages_from_file(file_path)
    chunks = chunk_document_pages(pages)
    file_size = file_path.stat().st_size
    ext = file_path.suffix.lower().lstrip(".").upper()

    with get_db_connection() as conn:
        conn.execute("DELETE FROM knowledge_documents WHERE doc_code = ?", (doc_code,))
        doc_id = execute_insert(
            conn,
            """
            INSERT INTO knowledge_documents
            (doc_code, title, category, version, file_name, file_type, file_size_bytes, uploaded_by, chunk_count, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (doc_code, title, category, version, file_path.name, ext, file_size, uploaded_by, len(chunks)),
        )
        for ch in chunks:
            execute_insert(
                conn,
                """
                INSERT INTO document_chunks
                (document_id, chunk_index, page_number, section_title, content, token_count, keywords_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    doc_id,
                    ch["chunk_index"],
                    ch["page_number"],
                    ch["section_title"],
                    ch["content"],
                    ch["token_count"],
                    ch["keywords_json"],
                ),
            )
    return doc_id
