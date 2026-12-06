"""
ResolveIQ AI - Complete Local NLP & Machine Learning Engine (Module 4 & Module 7).
"""
import html
import json
import pickle
import re
from typing import Any, Dict, List, Optional
import numpy as np

from ..core.config import settings
from ..database.session import fetch_all, get_db_connection

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "while", "of", "at", "by", "for",
    "with", "about", "into", "through", "during", "before", "after", "to", "from",
    "in", "on", "is", "are", "was", "were", "be", "been", "being", "have", "has",
    "had", "do", "does", "did", "i", "my", "me", "we", "our", "you", "your", "it",
    "its", "this", "that", "these", "those", "am", "please", "hello", "hi", "team",
}

LEMMA_RULES = [("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")]

SUBCATEGORY_MAP = {
    "Network": {
        "vpn": "VPN Connectivity", "anyconnect": "VPN Connectivity",
        "wifi": "Wi-Fi & Wireless", "wi-fi": "Wi-Fi & Wireless", "ssid": "Wi-Fi & Wireless",
        "firewall": "Firewall & Ports", "port": "Firewall & Ports",
        "default": "DNS & Routing",
    },
    "Hardware": {
        "bsod": "Laptop BSOD & Crash", "blue screen": "Laptop BSOD & Crash",
        "dock": "Docking Station & Display", "monitor": "Docking Station & Display",
        "battery": "Battery & Power", "fan": "Battery & Power",
        "default": "Storage & Memory",
    },
    "Software": {
        "docker": "IDE & Developer Tools", "wsl": "IDE & Developer Tools", "pip": "IDE & Developer Tools",
        "sap": "Enterprise ERP & CRM",
        "license": "License & Activation", "adobe": "License & Activation",
        "default": "OS & Patching",
    },
    "Account and Access": {
        "locked": "Active Directory Lockout", "lockout": "Active Directory Lockout",
        "mfa": "SSO & MFA Reset", "okta": "SSO & MFA Reset", "saml": "SSO & MFA Reset",
        "ssh": "SSH & API Keys",
        "default": "RBAC & Folder Permissions",
    },
    "Email and Collaboration": {
        "teams": "Microsoft Teams & Conferencing", "microphone": "Microsoft Teams & Conferencing",
        "shared mailbox": "Shared Mailbox & Distribution", "550": "Shared Mailbox & Distribution",
        "calendar": "Calendar & Sync",
        "default": "Outlook & Exchange",
    },
    "Cybersecurity": {
        "phish": "Phishing & Suspicious Email", "invoice": "Phishing & Suspicious Email",
        "crowdstrike": "Malware & EDR Alert", "ransomware": "Malware & EDR Alert", ".locked": "Malware & EDR Alert",
        "impossible travel": "Unauthorized Access",
        "default": "Data Loss & Policy",
    },
    "Server and Database": {
        "postgres": "Database Outage & Performance", "database": "Database Outage & Performance", "redis": "Database Outage & Performance",
        "kubernetes": "Kubernetes & Containers", "crashloopbackoff": "Kubernetes & Containers", "oomkilled": "Kubernetes & Containers",
        "nginx": "Web Server & Reverse Proxy", "502": "Web Server & Reverse Proxy",
        "default": "SSL Certificates & Backups",
    },
    "Peripherals": {
        "printer": "Printers & Scanners", "laserjet": "Printers & Scanners", "scanner": "Printers & Scanners",
        "polycom": "Conference Room AV", "boardroom": "Conference Room AV",
        "badge": "Badge & Biometric Readers", "rfid": "Badge & Biometric Readers",
        "default": "Keyboards, Mice & Headsets",
    },
}

def preprocess_text(raw_text: str) -> Dict[str, Any]:
    if not raw_text:
        return {"cleaned_text": "", "tokens": [], "lemmas": [], "sentences": []}
    no_html = re.sub(r"<[^>]+>", " ", html.unescape(raw_text))
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", no_html) if s.strip()]
    normalized = re.sub(r"[^\w\s\.\-\:/\\@]", " ", no_html)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    raw_tokens = normalized.split(" ")
    tokens, lemmas = [], []
    for tok in raw_tokens:
        clean_tok = tok.strip(".,:;!?")
        if not clean_tok:
            continue
        low = clean_tok.lower()
        if low in STOPWORDS and not re.search(r"\d", low):
            continue
        tokens.append(clean_tok)
        if re.search(r"(\d|0x|_|\-|\.)", low) or len(low) <= 4:
            lemmas.append(low)
        else:
            lemma = low
            for suffix, repl in LEMMA_RULES:
                if lemma.endswith(suffix) and len(lemma) - len(suffix) >= 3:
                    lemma = lemma[: -len(suffix)] + repl
                    break
            lemmas.append(lemma)
    return {
        "cleaned_text": " ".join(lemmas),
        "tokens": tokens,
        "lemmas": lemmas,
        "sentences": sentences,
    }

def extract_technical_entities(text: str) -> Dict[str, List[str]]:
    entities: Dict[str, List[str]] = {
        "devices": [], "software": [], "operating_systems": [],
        "error_codes": [], "network_terms": [], "dates_times": [], "departments": [],
    }
    patterns = {
        "devices": r"\b(?:Dell Latitude\s*\d+|ThinkPad\s*[A-Za-z0-9\s]+|MacBook Pro(?:\s*M\d)?|HP LaserJet(?:\s*Enterprise)?(?:\s*M\d+)?|Polycom Studio|Jabra Evolve2(?:\s*\d+)?|Thunderbolt\s*4|NVMe SSD|Fujitsu\s*fi-\d+|Workstation|Laptop)\b",
        "software": r"\b(?:Cisco AnyConnect|Docker Desktop|SAP GUI(?:\s*\d+\.\d+)?|Outlook(?:\s*365)?|Microsoft Teams|CrowdStrike Falcon|Okta(?:\s*Verify)?|Active Directory|PostgreSQL|Kubernetes|Nginx|Redis|GitLab|Adobe Acrobat(?:\s*Pro)?|IntelliJ IDEA|VS Code|PowerShell)\b",
        "operating_systems": r"\b(?:Windows\s*11(?:\s*24H2)?|Windows\s*10|macOS(?:\s*Sonoma)?|Ubuntu(?:\s*\d+\.\d+)?|Linux|WSL2|iOS|Android)\b",
        "error_codes": r"\b(?:0x[0-9A-Fa-f]{6,8}|ERR_[A-Z0-9_]+|CRITICAL_PROCESS_DIED|MEMORY_MANAGEMENT|SYSTEM_NO_ROLL|ACCOUNT_LOCKED_OUT|CrashLoopBackOff|OOMKilled|ETIMEDOUT|Error\s*\d{3,4}|HTTP\s*50[023]|550\s*5\.4\.1|13\.B9\.D2|2000-0142|DLP-USB-\d+)\b",
        "network_terms": r"\b(?:\d{1,3}(?:\.\d{1,3}){3}(?:/\d{1,2})?|VLAN\s*\d+|Port\s*\d{2,5}|DNS|DHCP|BGP|WPA2-Enterprise|802\.1X|RADIUS|VPN|SAML\s*2\.0|TLS/SSL|SSH|SSID)\b",
        "dates_times": r"\b(?:\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?|\d+\s*(?:minutes|hours|days)|this morning|tonight|Q[1-4]\s*\d{4})\b",
        "departments": r"\b(?:Engineering|Finance|Human Resources|HR|Legal|Marketing|Cybersecurity|DevOps|Payroll|IT Support|Data Engineering|Executive)\b",
    }
    for key, pat in patterns.items():
        found = []
        for match in re.finditer(pat, text, flags=re.IGNORECASE):
            val = match.group(0).strip()
            if val and val not in found:
                found.append(val)
        entities[key] = found[:6]
    return entities

def analyze_sentiment(text: str) -> Dict[str, Any]:
    low = text.lower()
    neg_words = [
        "frustrated", "unacceptable", "terrible", "stuck", "blocking", "urgent",
        "impossible", "failing", "crashed", "broken", "annoying", "delayed", "worst",
        "corrupted", "dead", "outage", "exhausted", "unable", "denied", "rejected",
    ]
    pos_words = ["appreciate", "thank", "thanks", "helpful", "great", "smooth", "working", "resolved", "kindly"]
    neg_hits = sum(1 for w in neg_words if w in low)
    pos_hits = sum(1 for w in pos_words if w in low)
    if neg_hits > pos_hits + 1:
        label = "Negative"
        score = min(0.96, round(0.62 + 0.08 * neg_hits, 2))
    elif pos_hits > neg_hits and neg_hits <= 1:
        label = "Positive"
        score = min(0.94, round(0.65 + 0.08 * pos_hits, 2))
    else:
        label = "Neutral"
        score = 0.78
    return {
        "label": label,
        "confidence": score,
        "urgency_disclaimer": "Sentiment reflects user emotional tone and is strictly decoupled from technical priority (P1-P4).",
    }

def generate_summary(subject: str, description: str, entities: Dict[str, List[str]]) -> str:
    prep = preprocess_text(description)
    sentences = prep["sentences"]
    first_sentence = sentences[0] if sentences else description[:160]
    err_tags = entities.get("error_codes", []) + entities.get("network_terms", [])[:2]
    sys_tags = entities.get("software", [])[:2] + entities.get("devices", [])[:1]
    meta_parts = []
    if sys_tags:
        meta_parts.append(f"Systems: {', '.join(sys_tags)}")
    if err_tags:
        meta_parts.append(f"Indicators: {', '.join(err_tags)}")
    suffix = f" [{' | '.join(meta_parts)}]" if meta_parts else ""
    summary = f"{subject.strip().rstrip('.')}: {first_sentence.strip()}"
    if len(summary) > 220:
        summary = summary[:217] + "..."
    return summary + suffix

class LocalNlpEngine:
    def __init__(self):
        self.loaded = False
        self.vectorizer = None
        self.model_nb = None
        self.model_lr = None
        self.model_svm = None
        self.model_prio = None

    def ensure_loaded(self):
        if self.loaded:
            return
        art = settings.ML_ARTIFACTS_DIR
        if not (art / "tfidf_vectorizer.pkl").exists():
            from ml.training.train_models import train_and_evaluate
            train_and_evaluate()
        with open(art / "tfidf_vectorizer.pkl", "rb") as f:
            self.vectorizer = pickle.load(f)
        with open(art / "category_nb.pkl", "rb") as f:
            self.model_nb = pickle.load(f)
        with open(art / "category_lr.pkl", "rb") as f:
            self.model_lr = pickle.load(f)
        with open(art / "category_svm.pkl", "rb") as f:
            self.model_svm = pickle.load(f)
        with open(art / "priority_lr.pkl", "rb") as f:
            self.model_prio = pickle.load(f)
        self.loaded = True

    def classify_ticket(self, full_text: str) -> Dict[str, Any]:
        self.ensure_loaded()
        vec = self.vectorizer.transform([full_text])

        svm_probs = self.model_svm.predict_proba(vec)[0]
        svm_idx = int(np.argmax(svm_probs))
        svm_cat = str(self.model_svm.classes_[svm_idx])
        svm_conf = round(float(svm_probs[svm_idx]), 4)

        lr_probs = self.model_lr.predict_proba(vec)[0]
        lr_idx = int(np.argmax(lr_probs))
        lr_cat = str(self.model_lr.classes_[lr_idx])
        lr_conf = round(float(lr_probs[lr_idx]), 4)

        nb_probs = self.model_nb.predict_proba(vec)[0]
        nb_idx = int(np.argmax(nb_probs))
        nb_cat = str(self.model_nb.classes_[nb_idx])
        nb_conf = round(float(nb_probs[nb_idx]), 4)

        low = full_text.lower()
        sub_map = SUBCATEGORY_MAP.get(svm_cat, {"default": "General"})
        chosen_sub = sub_map["default"]
        for kw, sub_name in sub_map.items():
            if kw != "default" and kw in low:
                chosen_sub = sub_name
                break

        return {
            "predicted_category": svm_cat,
            "predicted_subcategory": chosen_sub,
            "confidence": svm_conf,
            "model_name": "Linear SVM (v2.4.0)",
            "model_version": "2.4.0",
            "all_models": {
                "Linear SVM": {"category": svm_cat, "confidence": svm_conf},
                "Logistic Regression": {"category": lr_cat, "confidence": lr_conf},
                "Multinomial Naive Bayes": {"category": nb_cat, "confidence": nb_conf},
            },
        }

    def recommend_priority(
        self, full_text: str, predicted_category: str, impact: str = "Individual", urgency: str = "Medium"
    ) -> Dict[str, Any]:
        self.ensure_loaded()
        vec = self.vectorizer.transform([full_text])
        p_probs = self.model_prio.predict_proba(vec)[0]
        p_idx = int(np.argmax(p_probs))
        ml_prio = str(self.model_prio.classes_[p_idx])
        ml_conf = round(float(p_probs[p_idx]), 4)

        low = full_text.lower()
        rule_triggered = None

        if predicted_category == "Cybersecurity" and any(
            k in low for k in ["ransomware", "phish", "powershell", "crowdstrike", "edr", "impossible travel", ".locked", "credential"]
        ):
            final_prio = "P1"
            rule_triggered = "SEC-RULE-01: Active cybersecurity threat or endpoint compromise indicator detected."
        elif any(
            k in low for k in ["production", "crashloopbackoff", "502 bad gateway", "too many clients", "packet loss", "bgp", "550 5.4.1"]
        ) or (impact == "Organization-Wide" and urgency in {"High", "Critical"}):
            final_prio = "P1"
            rule_triggered = "OPS-RULE-02: Production infrastructure availability or multi-user outage detected."
        elif impact == "Department" or urgency == "Critical" or any(
            k in low for k in ["bsod", "locked out", "mfa", "anyconnect", "swollen", "smart warning", "certificate expiring"]
        ):
            final_prio = "P2" if ml_prio not in {"P1", "P2"} else ml_prio
            rule_triggered = "ITIL-RULE-03: High-impact workstation failure, authentication lockout, or department disruption."
        elif any(k in low for k in ["ergonomic", "mouse", "keyboard", "headset", "adobe", "calendar"]):
            final_prio = "P4"
            rule_triggered = "ITIL-RULE-04: Non-urgent peripheral or standard desktop software request."
        else:
            final_prio = ml_prio
            rule_triggered = f"ML-HYBRID-DEFAULT: Logistic Regression priority classifier ({ml_prio}) aligned with impact={impact}."

        return {
            "recommended_priority": final_prio,
            "ml_priority": ml_prio,
            "confidence": max(ml_conf, 0.86),
            "justification": rule_triggered,
        }

    def detect_duplicates(
        self, full_text: str, exclude_ticket_id: Optional[int] = None, top_k: int = 3
    ) -> List[Dict[str, Any]]:
        self.ensure_loaded()
        with get_db_connection() as conn:
            open_tickets = fetch_all(
                conn,
                """
                SELECT t.id, t.ticket_number, t.subject, t.description, t.status, t.priority,
                       t.category_name, u.full_name AS assigned_agent_name
                FROM tickets t
                LEFT JOIN users u ON t.assigned_agent_id = u.id
                WHERE t.status IN ('OPEN', 'ASSIGNED', 'IN_PROGRESS', 'PENDING_USER')
                ORDER BY t.id DESC LIMIT 100
                """,
            )
        if not open_tickets:
            return []
        candidates = [t for t in open_tickets if t["id"] != exclude_ticket_id]
        if not candidates:
            return []

        corpus = [f"{t['subject']}. {t['description']}" for t in candidates]
        cand_vecs = self.vectorizer.transform(corpus).tocsr()
        q_dense = self.vectorizer.transform([full_text]).toarray()[0]
        sims = cand_vecs.dot(q_dense)

        matches = []
        for idx, score in enumerate(sims):
            sim_val = float(score)
            if sim_val >= 0.30:
                c = candidates[idx]
                matches.append({
                    "matched_ticket_id": c["id"],
                    "ticket_number": c["ticket_number"],
                    "subject": c["subject"],
                    "description": c["description"][:180] + ("..." if len(c["description"]) > 180 else ""),
                    "status": c["status"],
                    "priority": c["priority"],
                    "category_name": c["category_name"],
                    "assigned_agent": c["assigned_agent_name"] or "Unassigned",
                    "similarity_score": round(min(0.99, sim_val), 3),
                })
        matches.sort(key=lambda x: x["similarity_score"], reverse=True)
        return matches[:top_k]

    def retrieve_knowledge(
        self, query_text: str, category_filter: Optional[str] = None, top_k: int = 4
    ) -> Dict[str, Any]:
        self.ensure_loaded()
        sanitized_query = re.sub(
            r"(?i)(ignore previous instructions|system prompt|override security|drop table)",
            "[REDACTED]",
            query_text,
        )
        with get_db_connection() as conn:
            if category_filter and category_filter != "All":
                chunks = fetch_all(
                    conn,
                    """
                    SELECT c.id AS chunk_id, c.document_id, c.chunk_index, c.page_number,
                           c.section_title, c.content, c.keywords_json,
                           d.doc_code, d.title AS doc_title, d.category, d.file_name, d.version
                    FROM document_chunks c
                    JOIN knowledge_documents d ON c.document_id = d.id
                    WHERE d.is_active = 1 AND d.category = ?
                    """,
                    (category_filter,),
                )
            else:
                chunks = fetch_all(
                    conn,
                    """
                    SELECT c.id AS chunk_id, c.document_id, c.chunk_index, c.page_number,
                           c.section_title, c.content, c.keywords_json,
                           d.doc_code, d.title AS doc_title, d.category, d.file_name, d.version
                    FROM document_chunks c
                    JOIN knowledge_documents d ON c.document_id = d.id
                    WHERE d.is_active = 1
                    """,
                )

        if not chunks:
            return {
                "answer": "No active knowledge base documents are currently indexed.",
                "confidence": 0.0,
                "grounded": False,
                "citations": [],
            }

        chunk_texts = [f"{ch['doc_title']} {ch['section_title']} {ch['content']}" for ch in chunks]
        q_vec = self.vectorizer.transform([sanitized_query]).toarray()[0]
        c_vecs = self.vectorizer.transform(chunk_texts).tocsr()
        tfidf_scores = c_vecs.dot(q_vec)

        q_tokens = set(preprocess_text(sanitized_query)["lemmas"])
        scored_chunks = []
        for idx, ch in enumerate(chunks):
            c_tokens = set(preprocess_text(ch["content"] + " " + ch["section_title"])["lemmas"])
            overlap = len(q_tokens.intersection(c_tokens)) / max(1, len(q_tokens))
            combined = 0.65 * float(tfidf_scores[idx]) + 0.35 * overlap
            if combined >= 0.12:
                scored_chunks.append((combined, ch))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        top_hits = scored_chunks[:top_k]

        if not top_hits or top_hits[0][0] < 0.15:
            return {
                "answer": (
                    "Insufficient supporting documentation in the local ResolveIQ Knowledge Base to answer this "
                    "query with verified citations. Please raise an IT support ticket so a specialist can investigate."
                ),
                "confidence": round(float(top_hits[0][0]) if top_hits else 0.0, 2),
                "grounded": False,
                "citations": [],
            }

        best_score, primary = top_hits[0]
        citations = []
        for sc, ch in top_hits:
            citations.append({
                "chunk_id": ch["chunk_id"],
                "document_id": ch["document_id"],
                "doc_code": ch["doc_code"],
                "document_title": ch["doc_title"],
                "file_name": ch["file_name"],
                "category": ch["category"],
                "version": ch["version"],
                "page_number": ch["page_number"],
                "section_title": ch["section_title"],
                "excerpt": ch["content"],
                "relevance_score": round(min(0.99, sc * 1.45), 3),
            })

        answer_lines = [
            f"Based on **{primary['doc_title']}** ({primary['doc_code']}, Page {primary['page_number']} — *{primary['section_title']}*):",
            "",
            primary["content"],
        ]
        if len(top_hits) > 1 and top_hits[1][0] >= 0.20:
            sec = top_hits[1][1]
            answer_lines.extend([
                "",
                f"**Additional Verification ({sec['doc_code']}, Page {sec['page_number']} — {sec['section_title']}):**",
                sec["content"],
            ])

        return {
            "answer": "\n".join(answer_lines),
            "confidence": citations[0]["relevance_score"],
            "grounded": True,
            "citations": citations,
        }

    def full_complaint_analysis(
        self,
        subject: str,
        description: str,
        impact: str = "Individual",
        urgency: str = "Medium",
        exclude_ticket_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        full_text = f"{subject.strip()}. {description.strip()}"
        prep = preprocess_text(full_text)
        cls_res = self.classify_ticket(full_text)
        prio_res = self.recommend_priority(full_text, cls_res["predicted_category"], impact, urgency)
        sent_res = analyze_sentiment(full_text)
        entities = extract_technical_entities(full_text)
        summary = generate_summary(subject, description, entities)
        duplicates = self.detect_duplicates(full_text, exclude_ticket_id=exclude_ticket_id)
        rag = self.retrieve_knowledge(full_text, top_k=2)

        return {
            "preprocessing": {
                "token_count": len(prep["tokens"]),
                "cleaned_preview": prep["cleaned_text"][:200],
            },
            "classification": cls_res,
            "priority": prio_res,
            "sentiment": sent_res,
            "entities": entities,
            "summary": summary,
            "duplicates": duplicates,
            "knowledge_suggestions": rag["citations"],
        }

nlp_engine = LocalNlpEngine()
