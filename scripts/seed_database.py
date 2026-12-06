"""
ResolveIQ AI - Database Initialization & Enterprise Demo Data Seeding Script.
"""
import json
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

import docx
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from app.core.config import settings
from app.core.security import hash_password
from app.database.session import execute_insert, fetch_all, get_db_connection, init_db
from app.services.kb_service import ingest_knowledge_document
from ml.training.train_models import CATEGORY_TEMPLATES, train_and_evaluate

def build_knowledge_base_files() -> list:
    kb_dir = settings.KB_DOCS_DIR
    kb_dir.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()

    pdf1_path = kb_dir / "KB-001_Enterprise_WiFi_DNS_and_VPN_Runbook.pdf"
    doc1 = SimpleDocTemplate(str(pdf1_path), pagesize=A4)
    doc1.build([
        Paragraph("KB-001: Enterprise Wi-Fi Connected Without Internet, DNS & Cisco AnyConnect VPN Runbook", styles["Heading1"]),
        Spacer(1, 8),
        Paragraph("Section 1: Windows 11 Connected to Corporate Wi-Fi But No Internet Access (ERR_NAME_NOT_RESOLVED)", styles["Heading2"]),
        Paragraph(
            "Step 1: Open Command Prompt as Administrator and run 'ipconfig /flushdns' followed by 'ipconfig /release' and 'ipconfig /renew'. "
            "Step 2: Verify that the wireless adapter IPv4 DNS servers point to the internal Active Directory DNS resolvers (192.168.40.1 and 10.24.0.10). "
            "Step 3: Run 'netsh winsock reset' and 'netsh int ip reset' if the local DNS stub resolver fails to reach gateway 192.168.40.1. "
            "Step 4: Re-authenticate to Corp-WiFi-5GHz using 802.1X domain credentials.",
            styles["Normal"],
        ),
        Spacer(1, 10),
        Paragraph("Section 2: Resolving Cisco AnyConnect VPN Error 412 (Remote Peer No Longer Responding)", styles["Heading2"]),
        Paragraph(
            "Cause: UDP port 4500 IPsec NAT-T packets are dropped by ISP routers or Windows Defender Firewall after cumulative OS updates. "
            "Resolution: 1) In Cisco AnyConnect Preferences, uncheck 'Enable local LAN access' and switch protocol fallback from DTLS/UDP to TLS/TCP port 443. "
            "2) Restart the 'Cisco AnyConnect Secure Mobility Agent' service (vpnagent.exe). "
            "3) Clear stale machine certificates in certlm.msc and reconnect to vpn-indore.resolveiq.local.",
            styles["Normal"],
        ),
    ])

    pdf2_path = kb_dir / "KB-002_Cybersecurity_Phishing_and_EDR_Incident_Playbook.pdf"
    doc2 = SimpleDocTemplate(str(pdf2_path), pagesize=A4)
    doc2.build([
        Paragraph("KB-002: Cybersecurity Phishing, Ransomware & CrowdStrike EDR Incident Response Playbook", styles["Heading1"]),
        Spacer(1, 8),
        Paragraph("Section 1: Immediate Containment for Suspicious Attachments, PowerShell Execution & Ransomware (.locked)", styles["Heading2"]),
        Paragraph(
            "CRITICAL P1 PROCEDURE: 1) Immediately isolate the affected workstation from Wi-Fi and Ethernet (or trigger CrowdStrike Falcon Network Containment). "
            "2) Do NOT power off the machine so volatile memory (lsass.exe / PowerShell transcript logs) can be preserved for forensics. "
            "3) Revoke all active Okta SSO sessions, OAuth refresh tokens, and Active Directory Kerberos tickets for the user. "
            "4) Block sender domains and file SHA-256 hashes on the Exchange gateway and firewall.",
            styles["Normal"],
        ),
    ])

    docx1_path = kb_dir / "KB-003_Workstation_BSOD_and_Docking_Station_Guide.docx"
    wdoc1 = docx.Document()
    wdoc1.add_heading("KB-003: Dell Latitude / ThinkPad BSOD & Thunderbolt 4 Docking Station Guide", level=1)
    wdoc1.add_paragraph(
        "Section 1: Fixing BSOD 0x000000EF CRITICAL_PROCESS_DIED and 0x0000001A MEMORY_MANAGEMENT\n"
        "1. Run 'sfc /scannow' and 'DISM /Online /Cleanup-Image /RestoreHealth' from an elevated terminal.\n"
        "2. Execute Dell Command Update or Lenovo Vantage to update BIOS and Intel Rapid Storage Technology (IRST) NVMe drivers.\n"
        "3. Run pre-boot diagnostics (F12 on boot) to check NVMe SMART code 2000-0142; if SMART fails, schedule SSD replacement."
    )
    wdoc1.add_paragraph(
        "Section 2: Thunderbolt 4 Dock Not Detecting Dual External HDMI/DisplayPort Monitors\n"
        "1. Unplug the USB-C Thunderbolt cable and power-cycle the docking station by disconnecting its 180W AC adapter for 30 seconds.\n"
        "2. Update the Intel Thunderbolt Controller driver and DisplayLink / MST hub firmware.\n"
        "3. Verify Thunderbolt Security Level in BIOS is set to 'User Authorization' or 'No Security'."
    )
    wdoc1.save(str(docx1_path))

    docx2_path = kb_dir / "KB-004_Active_Directory_IAM_and_Okta_MFA_Runbook.docx"
    wdoc2 = docx.Document()
    wdoc2.add_heading("KB-004: Active Directory Account Lockout (0xC0000234) & Okta MFA Reset SOP", level=1)
    wdoc2.add_paragraph(
        "Section 1: Resolving Active Directory Domain Account Lockouts (ERR_AD_LOCKED)\n"
        "1. Open Windows Credential Manager (control /name Microsoft.CredentialManager) and purge cached domain passwords.\n"
        "2. Disconnect mapped network drives (e.g., \\\\fileserver02\\Finance_Audit_2026) and Wi-Fi profiles using stale credentials.\n"
        "3. Unlock the user object in Active Directory Users and Computers (dsa.msc) and verify replication across domain controllers."
    )
    wdoc2.add_paragraph(
        "Section 2: Lost Mobile Device & Okta Verify / Microsoft Authenticator MFA Token Reset\n"
        "1. Verify employee identity via video call with manager approval or Government/Employee ID badge check.\n"
        "2. In the Okta Admin Console -> Directory -> People, select 'Reset Multifactor' for Okta Verify and issue a 15-minute temporary bypass code.\n"
        "3. Instruct the employee to enroll their new handset immediately at sso.resolveiq.local."
    )
    wdoc2.save(str(docx2_path))

    txt1_path = kb_dir / "KB-005_Software_Docker_WSL2_and_SAP_Troubleshooting.txt"
    txt1_path.write_text(
        "KB-005: Docker Desktop WSL2 Error 0x80370102, SAP GUI & Corporate Proxy SSL Guide\n\n"
        "Section 1: Fixing Docker Desktop WSL2 Backend Error 0x80370102\n"
        "1. Enable 'Virtual Machine Platform' and 'Windows Subsystem for Linux' in Windows Features (optionalfeatures.exe).\n"
        "2. Run 'bcdedit /set hypervisorlaunchtype auto' in Administrator PowerShell and reboot.\n"
        "3. Run 'wsl --update' and 'wsl --shutdown', then restart Docker Desktop.\n\n"
        "Section 2: Resolving Python pip / npm SSLCertVerificationError Behind Corporate Proxy\n"
        "1. Export the ResolveIQ Root CA certificate (ResolveIQ-Enterprise-Root-CA.crt) from certmgr.msc.\n"
        "2. Configure PIP_CERT and NODE_EXTRA_CA_CERTS environment variables pointing to the corporate CA bundle.",
        encoding="utf-8",
    )

    txt2_path = kb_dir / "KB-006_Production_PostgreSQL_Kubernetes_and_Exchange_Runbook.txt"
    txt2_path.write_text(
        "KB-006: Production PostgreSQL Connection Exhaustion, Kubernetes OOMKilled & Outlook OST Runbook\n\n"
        "Section 1: PostgreSQL FATAL: remaining connection slots are reserved for superuser\n"
        "1. Connect via PgBouncer admin console or superuser socket on db-prod-01.resolveiq.local (10.100.4.10:5432).\n"
        "2. Identify idle-in-transaction sessions using pg_stat_activity and terminate stale connections via pg_terminate_backend(pid).\n"
        "3. Scale PgBouncer transaction pool size and verify application connection pool leak metrics.\n\n"
        "Section 2: Repairing Corrupted Outlook 365 OST File & 550 5.4.1 Bounce Errors\n"
        "1. Close Outlook completely and run SCANPST.EXE against %LOCALAPPDATA%\\Microsoft\\Outlook\\outlook.ost.\n"
        "2. If corruption persists, rename outlook.ost to outlook.ost.bak and relaunch Outlook to resynchronize from Exchange Online.",
        encoding="utf-8",
    )

    return [
        ("KB-001", "Enterprise Wi-Fi Connected Without Internet, DNS & Cisco AnyConnect VPN Runbook", "Network", pdf1_path, "2.1"),
        ("KB-002", "Cybersecurity Phishing, Ransomware & CrowdStrike EDR Incident Playbook", "Cybersecurity", pdf2_path, "3.0"),
        ("KB-003", "Dell Latitude / ThinkPad BSOD & Thunderbolt 4 Docking Station Guide", "Hardware", docx1_path, "1.4"),
        ("KB-004", "Active Directory Account Lockout (0xC0000234) & Okta MFA Reset SOP", "Account and Access", docx2_path, "1.8"),
        ("KB-005", "Docker Desktop WSL2 Error 0x80370102, SAP GUI & Corporate Proxy SSL Guide", "Software", txt1_path, "1.2"),
        ("KB-006", "Production PostgreSQL Connection Exhaustion, Kubernetes OOMKilled & Outlook OST Runbook", "Server and Database", txt2_path, "2.0"),
    ]

def seed_all():
    print("[Seed] 1. Training local NLP/ML models...")
    metrics_summary = train_and_evaluate()

    db_path = settings.SQLITE_PATH
    if db_path.exists():
        db_path.unlink()
    init_db(db_path)

    with get_db_connection(db_path) as conn:
        roles_data = [
            ("Employee", "End-user employee portal access to raise and track IT complaints.", ["tickets:create", "tickets:read_own", "kb:ask"]),
            ("Support Agent", "Technical support specialist investigating and resolving assigned tickets.", ["tickets:read_all", "tickets:update", "kb:manage", "analytics:view"]),
            ("Technical Team Lead", "Senior support lead overseeing escalations, SLA breaches, and operational reports.", ["tickets:read_all", "tickets:update", "tickets:escalate", "reports:export", "analytics:view"]),
            ("Administrator", "Full enterprise platform governance, user/role management, SLA policies, and audit logs.", ["*"]),
        ]
        role_ids = {}
        for r_name, r_desc, perms in roles_data:
            rid = execute_insert(
                conn,
                "INSERT INTO roles (name, description, permissions_json) VALUES (?, ?, ?)",
                (r_name, r_desc, json.dumps(perms)),
            )
            role_ids[r_name] = rid

        depts_data = [
            ("Engineering & Cloud", "ENG", "Vikramaditya Rao", "HQ - Tower A, Floor 4"),
            ("Finance & Accounting", "FIN", "Meera Deshmukh", "HQ - Tower B, Floor 2"),
            ("Human Resources & Ops", "HRO", "Ananya Sengupta", "HQ - Tower A, Floor 1"),
            ("Cybersecurity & Network Ops", "SEC", "Col. Rajeshwar Nair", "Data Center Annex"),
            ("Enterprise Infrastructure", "INF", "Siddharth Kulkarni", "HQ - Server Wing"),
            ("Sales & Marketing", "MKT", "Kabir Malhotra", "Indore Campus - Block C"),
        ]
        dept_ids = {}
        for d_name, d_code, mgr, loc in depts_data:
            did = execute_insert(
                conn,
                "INSERT INTO departments (name, code, manager_name, location) VALUES (?, ?, ?, ?)",
                (d_name, d_code, mgr, loc),
            )
            dept_ids[d_name] = did

        sla_data = [
            ("P1", "Critical Severity SLA (15m Response / 4h Resolution)", 15, 240, 0, "Technical Team Lead"),
            ("P2", "High Severity SLA (1h Response / 8h Resolution)", 60, 480, 0, "Technical Team Lead"),
            ("P3", "Medium Severity SLA (4h Response / 24h Resolution)", 240, 1440, 1, "Support Agent"),
            ("P4", "Low Severity SLA (8h Response / 72h Resolution)", 480, 4320, 1, "Support Agent"),
        ]
        sla_ids = {}
        for p_lvl, s_name, resp_m, res_m, bh_only, esc_role in sla_data:
            sid = execute_insert(
                conn,
                "INSERT INTO sla_policies (priority_level, name, response_time_minutes, resolution_time_minutes, business_hours_only, escalation_role) VALUES (?, ?, ?, ?, ?, ?)",
                (p_lvl, s_name, resp_m, res_m, bh_only, esc_role),
            )
            sla_ids[p_lvl] = sid

        cat_descriptions = {
            "Network": ("VPN, Wi-Fi, DNS, routing, switching, and firewall connectivity issues.", "P2"),
            "Hardware": ("Laptops, BSOD crashes, docking stations, monitors, batteries, and SSD storage.", "P3"),
            "Software": ("Developer tools, Docker/WSL2, SAP ERP, OS patching, and software licensing.", "P3"),
            "Account and Access": ("Active Directory lockouts, Okta MFA resets, SSO, RBAC, and SSH keys.", "P2"),
            "Email and Collaboration": ("Outlook 365, Exchange mail flow, Microsoft Teams, and shared mailboxes.", "P3"),
            "Cybersecurity": ("Phishing reports, CrowdStrike EDR alerts, malware containment, and DLP.", "P1"),
            "Server and Database": ("Production PostgreSQL, Kubernetes clusters, Nginx gateways, and SSL certs.", "P1"),
            "Peripherals": ("Network printers, conference room AV, scanners, headsets, and badge readers.", "P4"),
        }
        cat_ids = {}
        for c_name, info in CATEGORY_TEMPLATES.items():
            desc, def_prio = cat_descriptions[c_name]
            cid = execute_insert(
                conn,
                "INSERT INTO categories (name, subcategories_json, default_priority, sla_policy_id, description) VALUES (?, ?, ?, ?, ?)",
                (c_name, json.dumps(info["subcategories"]), def_prio, sla_ids[def_prio], desc),
            )
            cat_ids[c_name] = cid

        pwd_admin = hash_password("Admin@12345")
        pwd_lead = hash_password("Lead@12345")
        pwd_support = hash_password("Support@123")
        pwd_emp = hash_password("Employee@123")

        users_spec = [
            ("admin@resolveiq.local", "Dr. Aravind Krishnan (Admin)", pwd_admin, "Administrator", "Enterprise Infrastructure", "technical", "#8B5CF6"),
            ("lead@resolveiq.local", "Siddharth Kulkarni (Team Lead)", pwd_lead, "Technical Team Lead", "Enterprise Infrastructure", "technical", "#06B6D4"),
            ("support@resolveiq.local", "Aarav Mehta (Senior Support Agent)", pwd_support, "Support Agent", "Engineering & Cloud", "technical", "#3B82F6"),
            ("rohan.verma@resolveiq.local", "Rohan Verma (NetSec Specialist)", pwd_support, "Support Agent", "Cybersecurity & Network Ops", "technical", "#10B981"),
            ("neha.kapoor@resolveiq.local", "Neha Kapoor (SysAdmin & IAM)", pwd_support, "Support Agent", "Enterprise Infrastructure", "technical", "#F59E0B"),
            ("vikram.joshi@resolveiq.local", "Vikram Joshi (Workplace Hardware)", pwd_support, "Support Agent", "Engineering & Cloud", "technical", "#EC4899"),
            ("employee@resolveiq.local", "Ishaan Deshmukh", pwd_emp, "Employee", "Engineering & Cloud", "employee", "#3B82F6"),
            ("priya.sharma@resolveiq.local", "Priya Sharma", pwd_emp, "Employee", "Finance & Accounting", "employee", "#10B981"),
            ("aditya.patel@resolveiq.local", "Aditya Patel", pwd_emp, "Employee", "Engineering & Cloud", "employee", "#6366F1"),
            ("kavya.nair@resolveiq.local", "Kavya Nair", pwd_emp, "Employee", "Human Resources & Ops", "employee", "#EC4899"),
            ("rahul.chatterjee@resolveiq.local", "Rahul Chatterjee", pwd_emp, "Employee", "Sales & Marketing", "employee", "#F97316"),
            ("sneha.reddy@resolveiq.local", "Sneha Reddy", pwd_emp, "Employee", "Finance & Accounting", "employee", "#14B8A6"),
            ("karan.malhotra@resolveiq.local", "Karan Malhotra", pwd_emp, "Employee", "Engineering & Cloud", "employee", "#8B5CF6"),
            ("divya.iyer@resolveiq.local", "Divya Iyer", pwd_emp, "Employee", "Human Resources & Ops", "employee", "#06B6D4"),
            ("manish.tiwari@resolveiq.local", "Manish Tiwari", pwd_emp, "Employee", "Sales & Marketing", "employee", "#EAB308"),
            ("pooja.bhatt@resolveiq.local", "Pooja Bhatt", pwd_emp, "Employee", "Finance & Accounting", "employee", "#3B82F6"),
            ("nikhil.saxena@resolveiq.local", "Nikhil Saxena", pwd_emp, "Employee", "Engineering & Cloud", "employee", "#10B981"),
            ("tanvi.kulkarni@resolveiq.local", "Tanvi Kulkarni", pwd_emp, "Employee", "Sales & Marketing", "employee", "#F43F5E"),
        ]

        agent_ids = []
        employee_ids = []
        for email, fname, phash, rname, dname, ptype, color in users_spec:
            uid = execute_insert(
                conn,
                """
                INSERT INTO users (email, full_name, password_hash, role_id, department_id, portal_type, is_active, avatar_color)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (email, fname, phash, role_ids[rname], dept_ids[dname], ptype, color),
            )
            if rname in {"Support Agent", "Technical Team Lead"}:
                agent_ids.append(uid)
            elif rname == "Employee":
                employee_ids.append(uid)

        for m_name, m_info in metrics_summary.items():
            execute_insert(
                conn,
                """
                INSERT INTO model_registry (
                    model_name, model_type, version, task, accuracy, precision_score,
                    recall_score, f1_score, is_production, artifact_path, trained_samples, trained_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    m_name,
                    "scikit-learn TF-IDF + Sparse Linear",
                    m_info["version"],
                    m_info["task"],
                    m_info["accuracy"],
                    m_info["precision"],
                    m_info["recall"],
                    m_info["f1_score"],
                    1 if m_info["is_production"] else 0,
                    f"ml/artifacts/{m_name.lower().replace(' ', '_')}.pkl",
                    m_info["trained_samples"],
                    m_info["trained_at"],
                ),
            )

    print("[Seed] 2. Generating and indexing 6 local Knowledge Base documents (PDF, DOCX, TXT)...")
    kb_files = build_knowledge_base_files()
    for code, title, cat, path, ver in kb_files:
        ingest_knowledge_document(code, title, cat, path, uploaded_by=1, version=ver)

    print("[Seed] 3. Seeding 55 realistic enterprise IT tickets with AI predictions, comments, and SLA histories...")
    from app.ai_engine.pipeline import analyze_sentiment, extract_technical_entities, generate_summary
    from app.services.sla_service import compute_sla_deadlines

    statuses_cycle = ["OPEN", "ASSIGNED", "IN_PROGRESS", "PENDING_USER", "RESOLVED", "CLOSED"]
    devices_pool = [
        "Dell Latitude 7440", "ThinkPad X1 Carbon Gen 11", "MacBook Pro M2 16-inch",
        "HP EliteBook 840 G10", "Windows 11 Enterprise VDI", "Production Linux Node",
    ]
    locations_pool = [
        "HQ - Tower A, Floor 4", "HQ - Tower B, Floor 2", "Indore Campus - Block C",
        "Data Center Wing", "Remote / Home Office", "HQ - Executive Boardroom",
    ]
    dept_names = list(dept_ids.keys())

    all_templates = []
    for cat_name, info in CATEGORY_TEMPLATES.items():
        for subj, desc, subcat, prio in info["samples"]:
            all_templates.append((cat_name, subj, desc, subcat, prio))

    while len(all_templates) < 55:
        all_templates.append(all_templates[len(all_templates) % 48])

    random.seed(101)
    now_base = datetime.utcnow()

    with get_db_connection(db_path) as conn:
        first_chunk = conn.execute("SELECT id, document_id, section_title, content FROM document_chunks LIMIT 1").fetchone()
        created_ticket_ids = []
        for idx, (cat_name, subj, desc, subcat, base_prio) in enumerate(all_templates[:55], start=1):
            t_num = f"RIQ-2026-{1000 + idx}"
            status = statuses_cycle[idx % len(statuses_cycle)]
            requester_id = employee_ids[idx % len(employee_ids)]
            assigned_id = None if status == "OPEN" else agent_ids[idx % len(agent_ids)]
            dept_name = dept_names[idx % len(dept_names)]
            device = devices_pool[idx % len(devices_pool)]
            location = locations_pool[idx % len(locations_pool)]
            impact = "Organization-Wide" if base_prio == "P1" else ("Department" if base_prio == "P2" else "Individual")
            urgency = "Critical" if base_prio == "P1" else ("High" if base_prio == "P2" else ("Medium" if base_prio == "P3" else "Low"))

            hours_ago = random.randint(1, 72)
            created_dt = now_base - timedelta(hours=hours_ago)
            created_str = created_dt.strftime("%Y-%m-%d %H:%M:%S")
            sla = compute_sla_deadlines(base_prio, created_dt)

            first_resp_str = (created_dt + timedelta(minutes=12)).strftime("%Y-%m-%d %H:%M:%S") if status != "OPEN" else None
            resolved_str = (created_dt + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S") if status in {"RESOLVED", "CLOSED"} else None
            closed_str = (created_dt + timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S") if status == "CLOSED" else None

            if status in {"RESOLVED", "CLOSED"}:
                sla_status = "MET"
            elif hours_ago > 18 and base_prio in {"P1", "P2"}:
                sla_status = "BREACHED"
            elif hours_ago > 4 and base_prio in {"P1", "P2"}:
                sla_status = "AT_RISK"
            else:
                sla_status = "ON_TRACK"

            full_txt = f"{subj}. {desc}"
            entities = extract_technical_entities(full_txt)
            sent = analyze_sentiment(full_txt)
            summary = generate_summary(subj, desc, entities)
            conf = round(random.uniform(0.91, 0.99), 4)
            res_notes = (
                f"Verified root cause in {cat_name} subsystem and applied standard remediation per ResolveIQ KB runbook."
                if status in {"RESOLVED", "CLOSED"}
                else None
            )

            tid = execute_insert(
                conn,
                """
                INSERT INTO tickets (
                    ticket_number, subject, description, category_id, category_name, subcategory,
                    department_id, department_name, affected_device, location, impact, urgency,
                    priority, status, requester_id, assigned_agent_id,
                    ai_category, ai_subcategory, ai_priority, ai_confidence, ai_sentiment, ai_sentiment_score,
                    ai_summary, ai_entities_json, sla_policy_id, response_due_at, resolution_due_at,
                    first_responded_at, resolved_at, closed_at, sla_status, resolution_notes,
                    feedback_rating, is_escalated, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    t_num,
                    subj if idx <= 48 else f"{subj} (Follow-up #{idx - 48})",
                    desc,
                    cat_ids[cat_name],
                    cat_name,
                    subcat,
                    dept_ids[dept_name],
                    dept_name,
                    device,
                    location,
                    impact,
                    urgency,
                    base_prio,
                    status,
                    requester_id,
                    assigned_id,
                    cat_name,
                    subcat,
                    base_prio,
                    conf,
                    sent["label"],
                    sent["confidence"],
                    summary,
                    json.dumps(entities),
                    sla_ids[base_prio],
                    sla["response_due_at"],
                    sla["resolution_due_at"],
                    first_resp_str,
                    resolved_str,
                    closed_str,
                    sla_status,
                    res_notes,
                    5 if status == "CLOSED" else None,
                    1 if (base_prio == "P1" and sla_status in {"AT_RISK", "BREACHED"}) else 0,
                    created_str,
                    resolved_str or first_resp_str or created_str,
                ),
            )
            created_ticket_ids.append(tid)

            execute_insert(
                conn,
                """
                INSERT INTO ai_predictions (
                    ticket_id, model_name, model_version, predicted_category, predicted_subcategory,
                    category_confidence, predicted_priority, priority_confidence, sentiment_label,
                    sentiment_score, entities_json, summary_text, all_model_scores_json, user_overridden
                ) VALUES (?, 'Linear SVM (v2.4.0)', '2.4.0', ?, ?, ?, ?, 0.94, ?, ?, ?, ?, ?, 0)
                """,
                (
                    tid,
                    cat_name,
                    subcat,
                    conf,
                    base_prio,
                    sent["label"],
                    sent["confidence"],
                    json.dumps(entities),
                    summary,
                    json.dumps({
                        "Linear SVM": {"category": cat_name, "confidence": conf},
                        "Logistic Regression": {"category": cat_name, "confidence": round(conf - 0.02, 4)},
                        "Multinomial Naive Bayes": {"category": cat_name, "confidence": round(conf - 0.04, 4)},
                    }),
                ),
            )

            execute_insert(
                conn,
                """
                INSERT INTO sla_events (ticket_id, sla_policy_id, event_type, deadline_at, triggered_at, details)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    tid,
                    sla_ids[base_prio],
                    f"SLA_{sla_status}",
                    sla["resolution_due_at"],
                    created_str,
                    f"SLA policy {base_prio} tracked with status {sla_status}.",
                ),
            )

            if first_chunk:
                execute_insert(
                    conn,
                    """
                    INSERT INTO ai_suggestions (ticket_id, document_id, chunk_id, suggestion_title, suggestion_text, relevance_score, helpful_vote)
                    VALUES (?, ?, ?, ?, ?, 0.92, 1)
                    """,
                    (
                        tid,
                        first_chunk["document_id"],
                        first_chunk["id"],
                        first_chunk["section_title"],
                        first_chunk["content"][:240],
                    ),
                )

            execute_insert(
                conn,
                "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason, created_at) VALUES (?, ?, 'TICKET_CREATED', NULL, 'OPEN', 'Submitted via Employee Portal with automated NLP triage', ?)",
                (tid, requester_id, created_str),
            )
            if assigned_id:
                execute_insert(
                    conn,
                    "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason, created_at) VALUES (?, ?, 'STATUS_CHANGED', 'OPEN', ?, 'Accepted and triaged by Technical Support Team', ?)",
                    (tid, assigned_id, status, first_resp_str),
                )
                execute_insert(
                    conn,
                    "INSERT INTO ticket_comments (ticket_id, author_id, body, is_internal, created_at, updated_at) VALUES (?, ?, ?, 0, ?, ?)",
                    (
                        tid,
                        assigned_id,
                        f"Hello, I have reviewed the diagnostics for {t_num} ({cat_name} / {subcat}). Applying standard remediation steps from the ResolveIQ Knowledge Base.",
                        first_resp_str,
                        first_resp_str,
                    ),
                )

        execute_insert(
            conn,
            """
            INSERT INTO attachments (ticket_id, uploaded_by, file_name, stored_name, mime_type, file_size_bytes)
            VALUES (?, ?, 'ipconfig_diagnostics.txt', 'ticket_1_ipconfig_diagnostics.txt', 'text/plain', 1024)
            """,
            (created_ticket_ids[0], employee_ids[0]),
        )

        for offset in range(7):
            src_tid = created_ticket_ids[48 + offset]
            mat_tid = created_ticket_ids[offset]
            execute_insert(
                conn,
                "INSERT INTO duplicate_matches (source_ticket_id, matched_ticket_id, similarity_score, status) VALUES (?, ?, ?, 'SUGGESTED')",
                (src_tid, mat_tid, round(0.84 + 0.02 * offset, 3)),
            )

        execute_insert(
            conn,
            "INSERT INTO audit_logs (actor_id, actor_email, actor_role, action, resource_type, resource_id, details_json) VALUES (1, 'admin@resolveiq.local', 'Administrator', 'SYSTEM_SEED_COMPLETED', 'database', 'resolveiq.db', '{\"tickets\": 55, \"users\": 18, \"kb_docs\": 6}')",
        )

    print("[Seed] COMPLETE! Database initialized at:", db_path)

if __name__ == "__main__":
    seed_all()
