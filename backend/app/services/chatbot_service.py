"""Offline ResolveIQ conversational assistant with a feedback-trained contextual bandit.

The assistant uses the project's local TF-IDF/RAG index and deterministic ITSM
workflows. User feedback updates a contextual multi-armed-bandit policy in SQLite;
no network calls, hosted model, or API key are used.
"""
from __future__ import annotations

import json
import random
import re
import uuid
from typing import Any, Dict, List, Optional, Tuple

from ..ai_engine.pipeline import nlp_engine
from ..database.session import execute_insert, fetch_all, fetch_one, get_db_connection

ACTIONS = ("stepwise", "detailed", "quick_checks")
EPSILON = 0.12


def ensure_chatbot_tables() -> None:
    """Create chatbot tables idempotently so existing installations are upgraded."""
    with get_db_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS chatbot_conversations (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title TEXT NOT NULL DEFAULT 'New conversation',
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE INDEX IF NOT EXISTS idx_chatbot_conversations_user
                ON chatbot_conversations(user_id, updated_at DESC);

            CREATE TABLE IF NOT EXISTS chatbot_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL REFERENCES chatbot_conversations(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                intent TEXT,
                strategy TEXT,
                context_key TEXT,
                confidence REAL,
                grounded INTEGER NOT NULL DEFAULT 0,
                citations_json TEXT NOT NULL DEFAULT '[]',
                reward INTEGER,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE INDEX IF NOT EXISTS idx_chatbot_messages_conversation
                ON chatbot_messages(conversation_id, id);

            CREATE TABLE IF NOT EXISTS chatbot_policy_stats (
                context_key TEXT NOT NULL,
                action TEXT NOT NULL,
                impressions INTEGER NOT NULL DEFAULT 0,
                reward_total REAL NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                PRIMARY KEY(context_key, action)
            );
            """
        )
        columns = {row[1] for row in conn.execute("PRAGMA table_info(chatbot_messages)").fetchall()}
        if "context_key" not in columns:
            conn.execute("ALTER TABLE chatbot_messages ADD COLUMN context_key TEXT")


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _detect_intent(message: str) -> str:
    text = _normalise(message)
    if re.fullmatch(r"(hi|hello|hey|hii|good morning|good afternoon|good evening|namaste|namaskar)[!. ]*", text):
        return "greeting"
    if re.search(r"RIQ-\d{4}-\d+", message, flags=re.IGNORECASE) or any(
        p in text for p in ("my ticket", "my tickets", "ticket status", "track ticket", "status of ticket", "show tickets", "my complaints", "my incidents")
    ):
        return "ticket_status"
    if any(p in text for p in ("raise a ticket", "create a ticket", "new ticket", "submit a complaint", "report an issue", "raise complaint")):
        return "raise_ticket"
    if any(p in text for p in ("what can you do", "help menu", "how can you help", "what do you do", "capabilities")):
        return "capabilities"
    return "knowledge"


def _topic_bucket(text: str) -> str:
    low = _normalise(text)
    groups = {
        "network": ("wifi", "wi-fi", "internet", "dns", "dhcp", "vpn", "network", "connectivity", "gateway"),
        "identity": ("password", "login", "sign in", "account", "mfa", "otp", "sso", "active directory", "lockout"),
        "security": ("phishing", "malware", "virus", "crowdstrike", "edr", "security", "suspicious", "ransomware"),
        "email": ("outlook", "email", "mailbox", "exchange", "calendar", "teams", "attachment"),
        "workstation": ("windows", "laptop", "desktop", "blue screen", "bsod", "computer", "monitor", "keyboard"),
        "cloud": ("docker", "kubernetes", "postgres", "database", "server", "oomkilled", "container", "cloud"),
    }
    for bucket, words in groups.items():
        if any(word in low for word in words):
            return bucket
    return "general"


def _choose_action(context_key: str) -> str:
    """Epsilon-greedy contextual bandit; starts with a safe stepwise prior."""
    with get_db_connection() as conn:
        rows = fetch_all(
            conn,
            "SELECT action, impressions, reward_total FROM chatbot_policy_stats WHERE context_key = ?",
            (context_key,),
        )
        stats = {r["action"]: r for r in rows}
        for action in ACTIONS:
            if action not in stats:
                conn.execute(
                    "INSERT OR IGNORE INTO chatbot_policy_stats(context_key, action) VALUES (?, ?)",
                    (context_key, action),
                )
                stats[action] = {"action": action, "impressions": 0, "reward_total": 0.0}

        if random.random() < EPSILON:
            chosen = random.choice(ACTIONS)
        else:
            # A tiny optimism bonus encourages trying unexplored actions without
            # allowing exploration to override repeatedly poor feedback.
            scored = []
            for action in ACTIONS:
                item = stats[action]
                n = int(item["impressions"])
                mean_reward = (float(item["reward_total"]) / n) if n else 0.0
                optimism = 0.08 / (1 + n) ** 0.5
                scored.append((mean_reward + optimism, action))
            best = max(score for score, _ in scored)
            tied = [action for score, action in scored if abs(score - best) < 1e-9]
            chosen = "stepwise" if "stepwise" in tied else tied[0]

        conn.execute(
            "UPDATE chatbot_policy_stats SET impressions = impressions + 1, updated_at = datetime('now') WHERE context_key = ? AND action = ?",
            (context_key, chosen),
        )
    return chosen


def _record_message(
    conn,
    conversation_id: str,
    user_id: int,
    role: str,
    content: str,
    intent: Optional[str] = None,
    strategy: Optional[str] = None,
    confidence: Optional[float] = None,
    grounded: bool = False,
    citations: Optional[List[Dict[str, Any]]] = None,
    context_key: Optional[str] = None,
) -> int:
    return execute_insert(
        conn,
        """INSERT INTO chatbot_messages
           (conversation_id, user_id, role, content, intent, strategy, context_key, confidence, grounded, citations_json)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            conversation_id, user_id, role, content, intent, strategy, context_key,
            confidence, 1 if grounded else 0, json.dumps(citations or [], ensure_ascii=False),
        ),
    )


def _ticket_status_reply(user: Dict[str, Any], message: str = "") -> str:
    requested_number = re.search(r"RIQ-\d{4}-\d+", message, flags=re.IGNORECASE)
    with get_db_connection() as conn:
        if requested_number:
            rows = fetch_all(
                conn,
                """SELECT ticket_number, subject, status, priority, category_name, created_at
                   FROM tickets WHERE requester_id = ? AND upper(ticket_number) = upper(?) LIMIT 1""",
                (user["id"], requested_number.group(0)),
            )
        else:
            rows = fetch_all(
                conn,
                """SELECT ticket_number, subject, status, priority, category_name, created_at
                   FROM tickets WHERE requester_id = ? ORDER BY created_at DESC LIMIT 5""",
                (user["id"],),
            )
    if not rows:
        if requested_number:
            return "Ye ticket number aapke account ke saath linked nahi mila. Ticket number verify karein ya **My Tickets** page check karein."
        return "Mujhe aapke account se linked koi ticket nahi mila. Aap **Raise Complaint** page se naya IT ticket submit kar sakte hain."
    lines = ["Aapke recent tickets ye hain:"]
    for item in rows:
        lines.append(
            f"• **{item['ticket_number']}** — {item['subject']}\n  Status: **{item['status']}** | Priority: **{item['priority']}** | Category: {item['category_name']}"
        )
    lines.append("\nKisi ticket ki detailed progress dekhne ke liye **My Tickets** page open karein.")
    return "\n".join(lines)


def _format_grounded_answer(rag: Dict[str, Any], strategy: str) -> str:
    citations = rag.get("citations") or []
    if not rag.get("grounded") or not citations:
        return rag.get("answer") or "Mujhe local knowledge base mein is sawal ka verified jawab nahi mila."

    primary = citations[0]
    excerpt = (primary.get("excerpt") or "").strip()
    doc_label = f"{primary.get('doc_code', 'KB')} — {primary.get('document_title', 'Local runbook')} (Page {primary.get('page_number', 1)})"
    numbered = re.findall(r"^\s*\d+[.)]\s+(.+)$", excerpt, flags=re.MULTILINE)

    if strategy == "stepwise" and numbered:
        steps = numbered[:8]
        body = "\n".join(f"{idx}. {step.strip()}" for idx, step in enumerate(steps, 1))
        return f"Chaliye, is issue ko step-by-step check karte hain.\n\n{body}\n\n**Reference:** {doc_label}"

    if strategy == "quick_checks" and numbered:
        steps = numbered[:3]
        body = "\n".join(f"{idx}. {step.strip()}" for idx, step in enumerate(steps, 1))
        return f"Sabse pehle ye quick checks try karein:\n\n{body}\n\nAgar issue solve na ho, toh poora runbook reference: **{doc_label}**."

    return rag.get("answer") or f"Mujhe ye relevant guidance mili: {excerpt}\n\nReference: {doc_label}"


def _contextual_query(message: str, recent_messages: List[Dict[str, Any]]) -> str:
    # Short follow-ups such as "still not working" should keep the prior issue topic.
    words = _normalise(message).split()
    if len(words) <= 5:
        for previous in reversed(recent_messages):
            if previous.get("role") == "user" and previous.get("content"):
                return f"{previous['content']}\nFollow-up: {message}"
    return message


def send_chat_message(user: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
    ensure_chatbot_tables()
    message = str(payload.get("message") or "").strip()
    if len(message) < 1:
        raise ValueError("Please type a message before sending it.")
    if len(message) > 1200:
        raise ValueError("Message is too long. Please keep it under 1,200 characters.")

    conversation_id = str(payload.get("conversation_id") or "").strip() or uuid.uuid4().hex
    with get_db_connection() as conn:
        conversation = fetch_one(
            conn,
            "SELECT id, user_id FROM chatbot_conversations WHERE id = ?",
            (conversation_id,),
        )
        if conversation and int(conversation["user_id"]) != int(user["id"]):
            raise PermissionError("This conversation does not belong to the signed-in user.")
        if not conversation:
            title = message[:64] + ("…" if len(message) > 64 else "")
            conn.execute(
                "INSERT INTO chatbot_conversations(id, user_id, title) VALUES (?, ?, ?)",
                (conversation_id, user["id"], title),
            )
        recent = fetch_all(
            conn,
            "SELECT role, content FROM chatbot_messages WHERE conversation_id = ? ORDER BY id DESC LIMIT 8",
            (conversation_id,),
        )
        recent.reverse()
        _record_message(conn, conversation_id, user["id"], "user", message)
        conn.execute("UPDATE chatbot_conversations SET updated_at = datetime('now') WHERE id = ?", (conversation_id,))

    intent = _detect_intent(message)
    citations: List[Dict[str, Any]] = []
    confidence = 1.0
    grounded = False
    strategy: Optional[str] = None
    context_key: Optional[str] = None

    if intent == "greeting":
        reply = (
            f"Namaste {user.get('full_name', '').split(' ')[0] or 'there'}! Main **ResolveIQ Assistant** hoon. "
            "Aap mujhse Wi-Fi/VPN, Windows, password/MFA, Outlook, security alerts, ya IT tickets ke baare mein pooch sakte hain. "
            "Aap apne recent ticket ka status bhi pooch sakte hain."
        )
    elif intent == "ticket_status":
        reply = _ticket_status_reply(user, message)
    elif intent == "raise_ticket":
        if user.get("portal_type") == "employee" or user.get("role_name") == "Employee":
            reply = "Naya IT issue report karne ke liye sidebar se **Raise Complaint** open karein. Subject, exact error, affected device aur issue kab start hua—ye details add karne se support team jaldi help kar paayegi. Password, OTP ya recovery code kabhi ticket mein share na karein."
        else:
            reply = "Ticket submission employee portal ke **Raise Complaint** workflow se hoti hai. Support portal par aap incoming tickets ko queue se investigate aur update kar sakte hain."
    elif intent == "capabilities":
        reply = (
            "Main ye kaam kar sakta hoon:\n"
            "• Local runbooks se Wi-Fi, VPN, Windows, account, email aur security troubleshooting steps dhoondhna.\n"
            "• Aapke account ke recent ticket status dikhana.\n"
            "• Naya ticket raise karne ka sahi workflow batana.\n"
            "• Aapke 👍/👎 feedback se response format ki policy improve karna.\n\n"
            "Main internet/API use nahi karta. Knowledge-base se bahar ke sawalon par main uncertainty clearly bataunga."
        )
    else:
        query = _contextual_query(message, recent)
        rag = nlp_engine.retrieve_knowledge(query, top_k=4)
        citations = rag.get("citations") or []
        confidence = float(rag.get("confidence") or 0.0)
        grounded = bool(rag.get("grounded"))
        context_key = f"knowledge:{_topic_bucket(query)}:{'grounded' if grounded else 'unmatched'}"
        strategy = _choose_action(context_key) if grounded else None
        if grounded:
            reply = _format_grounded_answer(rag, strategy or "stepwise")
            reply += "\n\nAgar ye steps follow karne ke baad bhi problem rahe, exact error message aur device/OS bata dein."
        else:
            reply = (
                "Mujhe aapke sawal ke liye local ResolveIQ runbooks mein enough verified information nahi mili, "
                "isliye main guess karke risky steps nahi dunga.\n\n"
                "Thoda context share karein: **kaunsa device/OS**, **exact error message/code**, aur **issue kab se aa raha hai**? "
                "Agar service down hai, multiple users affected hain, ya security alert hai, toh IT ticket raise/escalate karein."
            )

    with get_db_connection() as conn:
        assistant_message_id = _record_message(
            conn, conversation_id, user["id"], "assistant", reply,
            intent=intent, strategy=strategy, confidence=confidence,
            grounded=grounded, citations=citations, context_key=context_key,
        )
        conn.execute("UPDATE chatbot_conversations SET updated_at = datetime('now') WHERE id = ?", (conversation_id,))

    return {
        "conversation_id": conversation_id,
        "message_id": assistant_message_id,
        "reply": reply,
        "intent": intent,
        "strategy": strategy,
        "confidence": round(confidence, 3),
        "grounded": grounded,
        "citations": citations,
        "learning": "feedback_bandit" if grounded else "rule_and_retrieval",
    }


def submit_chat_feedback(user: Dict[str, Any], payload: Dict[str, Any]) -> Dict[str, Any]:
    ensure_chatbot_tables()
    try:
        message_id = int(payload.get("message_id"))
    except (TypeError, ValueError):
        raise ValueError("A valid assistant message_id is required.")
    rating = payload.get("rating")
    reward = 1 if rating in (1, True, "up", "helpful", "positive") else -1 if rating in (-1, False, "down", "not_helpful", "negative") else 0
    if reward == 0:
        raise ValueError("Feedback rating must be positive or negative.")

    with get_db_connection() as conn:
        msg = fetch_one(
            conn,
            "SELECT id, role, user_id, intent, strategy, context_key, reward FROM chatbot_messages WHERE id = ?",
            (message_id,),
        )
        if not msg or msg["role"] != "assistant" or int(msg["user_id"]) != int(user["id"]):
            raise PermissionError("Assistant message not found for this user.")
        if not msg["strategy"] or not msg["context_key"]:
            raise ValueError("Learning feedback is available for knowledge-grounded replies only.")
        if msg["reward"] is not None:
            raise ValueError("Feedback has already been submitted for this reply.")
        conn.execute("UPDATE chatbot_messages SET reward = ? WHERE id = ?", (reward, message_id))
        if msg["strategy"] and msg["context_key"]:
            conn.execute(
                "UPDATE chatbot_policy_stats SET reward_total = reward_total + ?, updated_at = datetime('now') WHERE context_key = ? AND action = ?",
                (reward, msg["context_key"], msg["strategy"]),
            )
    return {"status": "recorded", "reward": reward, "message_id": message_id}


def list_conversations(user: Dict[str, Any]) -> Dict[str, Any]:
    ensure_chatbot_tables()
    with get_db_connection() as conn:
        items = fetch_all(
            conn,
            """SELECT c.id, c.title, c.created_at, c.updated_at,
                      (SELECT COUNT(*) FROM chatbot_messages m WHERE m.conversation_id = c.id) AS message_count
               FROM chatbot_conversations c WHERE c.user_id = ? ORDER BY c.updated_at DESC LIMIT 30""",
            (user["id"],),
        )
    return {"items": items}


def get_conversation(user: Dict[str, Any], conversation_id: str) -> Dict[str, Any]:
    ensure_chatbot_tables()
    with get_db_connection() as conn:
        conversation = fetch_one(
            conn,
            "SELECT id, title, created_at, updated_at FROM chatbot_conversations WHERE id = ? AND user_id = ?",
            (conversation_id, user["id"]),
        )
        if not conversation:
            raise PermissionError("Conversation not found for this user.")
        rows = fetch_all(
            conn,
            "SELECT id, role, content, intent, strategy, context_key, confidence, grounded, citations_json, reward, created_at FROM chatbot_messages WHERE conversation_id = ? ORDER BY id ASC",
            (conversation_id,),
        )
    messages = []
    for row in rows:
        messages.append({
            "id": row["id"], "role": row["role"], "content": row["content"],
            "intent": row["intent"], "strategy": row["strategy"],
            "confidence": row["confidence"], "grounded": bool(row["grounded"]),
            "citations": json.loads(row["citations_json"] or "[]"),
            "reward": row["reward"], "created_at": row["created_at"],
        })
    return {"conversation": conversation, "messages": messages}


def get_learning_stats(user: Dict[str, Any]) -> Dict[str, Any]:
    ensure_chatbot_tables()
    with get_db_connection() as conn:
        totals = fetch_one(
            conn,
            """SELECT COUNT(*) AS total, SUM(CASE WHEN reward = 1 THEN 1 ELSE 0 END) AS positive,
                      SUM(CASE WHEN reward = -1 THEN 1 ELSE 0 END) AS negative
               FROM chatbot_messages WHERE user_id = ? AND role = 'assistant'""",
            (user["id"],),
        ) or {"total": 0, "positive": 0, "negative": 0}
        strategies = fetch_all(
            conn,
            """SELECT p.action, SUM(p.impressions) AS impressions, SUM(p.reward_total) AS reward_total
               FROM chatbot_policy_stats p
               WHERE EXISTS (SELECT 1 FROM chatbot_messages m JOIN chatbot_conversations c ON c.id = m.conversation_id
                             WHERE c.user_id = ? AND m.strategy = p.action)
               GROUP BY p.action ORDER BY impressions DESC""",
            (user["id"],),
        )
    total = int(totals.get("total") or 0)
    positive = int(totals.get("positive") or 0)
    negative = int(totals.get("negative") or 0)
    rated = positive + negative
    return {
        "total_replies": total,
        "rated_replies": rated,
        "positive_feedback": positive,
        "negative_feedback": negative,
        "helpfulness_rate": round(positive / rated, 3) if rated else None,
        "strategies": strategies,
        "learning_method": "epsilon-greedy contextual multi-armed bandit",
        "offline": True,
    }
