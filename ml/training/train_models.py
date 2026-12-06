"""
ResolveIQ AI - Local NLP & Machine Learning Training Pipeline.
"""
import csv
import json
import pickle
import random
import sys
from datetime import datetime
from pathlib import Path
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.ai_engine.sparse_models import SparseLinearSVM, SparseLogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB

DATASETS_DIR = PROJECT_ROOT / "ml" / "datasets"
ARTIFACTS_DIR = PROJECT_ROOT / "ml" / "artifacts"
DATASETS_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

CATEGORY_TEMPLATES = {
    "Network": {
        "subcategories": ["VPN Connectivity", "Wi-Fi & Wireless", "DNS & Routing", "Firewall & Ports"],
        "samples": [
            ("Cisco AnyConnect VPN fails with error 412 after Windows 11 update", "Unable to establish corporate VPN tunnel from remote laptop. Cisco AnyConnect throws Error 412: The remote peer is no longer responding on gateway vpn-indore.resolveiq.local (IP 10.24.0.1).", "VPN Connectivity", "P2"),
            ("Connected to Corp-WiFi-5GHz on Floor 4 but no internet access DNS failure", "My Windows 11 laptop connects to the corporate Wi-Fi SSID but browser shows ERR_NAME_NOT_RESOLVED. ipconfig shows DNS server 192.168.40.1 is unreachable and ping to 8.8.8.8 times out.", "Wi-Fi & Wireless", "P2"),
            ("High packet loss and latency on VLAN 20 in Engineering wing", "Experiencing 35% packet loss when connecting to internal staging servers on subnet 10.12.20.0/24. SSH sessions drop every 3 minutes across the entire DevOps floor.", "DNS & Routing", "P1"),
            ("Firewall blocking outbound port 5432 to staging RDS subnet", "Need firewall rule inspection or port 5432 access opened between build runner 10.50.2.19 and staging subnet. Connection fails with ETIMEDOUT.", "Firewall & Ports", "P3"),
            ("Branch office router BGP session flapping causing intermittent outage", "All 40 users at the North Wing campus are losing connectivity to intranet apps every 10 minutes. Core switch logs indicate gateway interface Gi0/1 link flapping.", "DNS & Routing", "P1"),
            ("Unable to authenticate to 802.1X WPA2-Enterprise wireless network", "After changing domain password, laptop keeps prompting for RADIUS certificate on Corp-Secure Wi-Fi and disconnects with network authentication failed.", "Wi-Fi & Wireless", "P3"),
        ],
    },
    "Hardware": {
        "subcategories": ["Laptop BSOD & Crash", "Docking Station & Display", "Battery & Power", "Storage & Memory"],
        "samples": [
            ("Dell Latitude 7440 frequent BSOD CRITICAL_PROCESS_DIED 0x000000EF", "My Dell Latitude 7440 workstation crashes with a blue screen of death error code 0x000000EF CRITICAL_PROCESS_DIED whenever running heavy local builds or Docker containers.", "Laptop BSOD & Crash", "P2"),
            ("Thunderbolt 4 docking station not detecting dual HDMI monitors", "Plugged my ThinkPad X1 Carbon into the USB-C Thunderbolt dock at desk 4B. Charging works, but neither of the external Dell 27-inch monitors receives video signal.", "Docking Station & Display", "P3"),
            ("MacBook Pro M2 battery swollen and not holding charge beyond 15%", "Workstation battery drains within 12 minutes unplugged and the bottom aluminum chassis is slightly bulging near the trackpad. Requesting immediate hardware replacement.", "Battery & Power", "P2"),
            ("NVMe SSD SMART warning and read errors on engineering workstation", "BIOS diagnostics report SMART status failure code 2000-0142 on primary 1TB NVMe drive. System freezes during file saves.", "Storage & Memory", "P2"),
            ("Laptop fan running at max RPM with severe thermal throttling", "CPU temperature hits 98C during normal spreadsheet work and system becomes unresponsive. Cooling fan makes a grinding mechanical noise.", "Battery & Power", "P3"),
            ("RAM upgrade request and memory diagnostic failure MEMORY_MANAGEMENT", "Workstation crashed twice today with BSOD MEMORY_MANAGEMENT 0x0000001A when running local analytics workloads.", "Storage & Memory", "P3"),
        ],
    },
    "Software": {
        "subcategories": ["IDE & Developer Tools", "Enterprise ERP & CRM", "OS & Patching", "License & Activation"],
        "samples": [
            ("Docker Desktop WSL2 backend fails to start with error 0x80370102", "After installing the latest Windows cumulative KB patch, Docker Desktop fails to launch WSL2 engine with error code WslRegisterDistribution failed 0x80370102.", "IDE & Developer Tools", "P2"),
            ("SAP GUI 8.0 crashes with runtime error SYSTEM_NO_ROLL during invoice batch", "Finance team application SAP Logon closes unexpectedly when exporting monthly ledger entries. Error popup states memory allocation failed in sapgui.exe.", "Enterprise ERP & CRM", "P2"),
            ("JetBrains IntelliJ IDEA and VS Code enterprise license server unreachable", "Floating license server at http://licenses.resolveiq.local:8080 returns HTTP 503. IDE refuses to open project workspace.", "License & Activation", "P2"),
            ("Python virtual environment pip install blocked by local SSL certificate verification", "Running pip or npm inside corporate proxy fails with SSLCertVerificationError: unable to get local issuer certificate.", "IDE & Developer Tools", "P3"),
            ("Adobe Acrobat Pro DC license expired prompt on marketing workstation", "Received 'Your subscription cannot be verified' popup in Adobe Acrobat Pro despite active department seat assignment.", "License & Activation", "P4"),
            ("Windows 11 feature update 24H2 rollback loop at 78% installation", "System attempts automated software update every morning, fails with error 0x800f0922, and takes 40 minutes reverting changes.", "OS & Patching", "P3"),
        ],
    },
    "Account and Access": {
        "subcategories": ["Active Directory Lockout", "SSO & MFA Reset", "RBAC & Folder Permissions", "SSH & API Keys"],
        "samples": [
            ("Active Directory account locked out after password rotation ERR_AD_LOCKED", "My corporate domain account is locked out and I cannot sign into Windows or intranet portal. Error code 0xC0000234 ACCOUNT_LOCKED_OUT.", "Active Directory Lockout", "P2"),
            ("Lost phone need Okta MFA authenticator token reset urgently", "Replaced my mobile handset and lost Microsoft Authenticator / Okta Verify push enrollment. Cannot access any SSO cloud applications.", "SSO & MFA Reset", "P2"),
            ("Access denied 0x80070005 to Finance Q4 audit shared network drive", "Need read/write security group permission granted on \\\\fileserver02\\Finance_Audit_2026 for new senior financial analyst.", "RBAC & Folder Permissions", "P3"),
            ("GitLab SSH public key rejected with Permission denied (publickey)", "Unable to git push to internal repository git.resolveiq.local. IAM developer role sync appears stuck after team transfer.", "SSH & API Keys", "P3"),
            ("New joiner onboarding account provisioning delayed for 3 engineering interns", "Three new hires in Data Engineering still have not received their Active Directory credentials or SSO role bindings.", "Active Directory Lockout", "P3"),
            ("SAML 2.0 assertion validation failed when logging into HR portal", "Clicking HR Payroll tile in SSO dashboard returns HTTP 400 Invalid SAML Response Clock Skew detected.", "SSO & MFA Reset", "P2"),
        ],
    },
    "Email and Collaboration": {
        "subcategories": ["Outlook & Exchange", "Microsoft Teams & Conferencing", "Shared Mailbox & Distribution", "Calendar & Sync"],
        "samples": [
            ("Outlook 365 stuck on Trying to connect and OST file corrupted", "Microsoft Outlook desktop client freezes on launch with error 'Cannot open your default email folders. The file outlook.ost is in use or damaged'.", "Outlook & Exchange", "P3"),
            ("Microsoft Teams screen sharing freezes and microphone audio drops in calls", "During client meetings on Microsoft Teams, screen sharing lags severely and audio cuts out with media transport error.", "Microsoft Teams & Conferencing", "P3"),
            ("External customer emails bouncing back with 550 5.4.1 Relay Access Denied", "Clients attempting to email billing@resolveiq.local receive NDR bounce code 550 5.4.1 recipient address rejected by Exchange gateway.", "Shared Mailbox & Distribution", "P1"),
            ("Unable to send emails from shared mailbox support-tier1@resolveiq.local", "Getting 'You do not have permission to send the message on behalf of the specified user' when replying to customer inquiries.", "Shared Mailbox & Distribution", "P2"),
            ("Outlook calendar meeting invites disappearing and not syncing with mobile", "Accepted calendar invitations vanish from desktop calendar view and room booking status fails to update.", "Calendar & Sync", "P4"),
            ("Mailbox storage quota full 50GB limit reached cannot receive new mail", "Warning banner states mailbox has exceeded 49.8 GB quota and incoming messages are being queued.", "Outlook & Exchange", "P2"),
        ],
    },
    "Cybersecurity": {
        "subcategories": ["Phishing & Suspicious Email", "Malware & EDR Alert", "Unauthorized Access", "Data Loss & Policy"],
        "samples": [
            ("URGENT: Clicked suspicious invoice attachment and PowerShell window flashed", "Opened an email attachment named Invoice_Oct_Payment.zip from an unknown sender. A black cmd/powershell window opened briefly and closed. Disconnected laptop from Wi-Fi immediately.", "Phishing & Suspicious Email", "P1"),
            ("CrowdStrike Falcon EDR alert: Suspicious credential dumping process blocked", "Endpoint security agent triggered high-severity alert on workstation ENG-LT-049 for unauthorized lsass.exe memory read attempt.", "Malware & EDR Alert", "P1"),
            ("Multiple impossible travel login alerts from foreign IP 185.220.101.45", "Received 6 MFA push notifications at 2:00 AM for my corporate account from an unfamiliar IP address when I was not working.", "Unauthorized Access", "P1"),
            ("Coordinated phishing campaign targeting Payroll department with fake SSO link", "Multiple HR and Finance employees received spoofed emails asking to verify payroll bank details at resolveiq-sso-verify.com.", "Phishing & Suspicious Email", "P1"),
            ("USB storage device blocked by DLP policy need temporary encrypted exception", "Endpoint DLP agent blocked external encrypted SSD transfer for legal discovery archive with policy code DLP-USB-09.", "Data Loss & Policy", "P3"),
            ("Suspected ransomware file extension .locked appearing on department file share", "Files inside the shared marketing folder on NAS-03 are being renamed with .locked extension and a README_RECOVER.txt file appeared.", "Malware & EDR Alert", "P1"),
        ],
    },
    "Server and Database": {
        "subcategories": ["Database Outage & Performance", "Kubernetes & Containers", "Web Server & Reverse Proxy", "SSL Certificates & Backups"],
        "samples": [
            ("Production PostgreSQL cluster connection pool exhausted FATAL: too many clients", "Primary database db-prod-01.resolveiq.local (10.100.4.10:5432) is rejecting connections with 'FATAL: remaining connection slots are reserved for superuser'. Customer portal is returning HTTP 500.", "Database Outage & Performance", "P1"),
            ("Kubernetes microservices in CrashLoopBackOff on eks-prod-cluster", "Order processing pods in namespace prod-core are restarting every 45 seconds with OOMKilled exit code 137.", "Kubernetes & Containers", "P1"),
            ("Nginx reverse proxy returning 502 Bad Gateway on internal API gateway", "Upstream application servers behind api-gw.resolveiq.local are timing out after 30s causing widespread 502 Bad Gateway errors.", "Web Server & Reverse Proxy", "P1"),
            ("Redis cache cluster high memory fragmentation and eviction spike", "Staging Redis node 10.100.8.22 reached maxmemory policy limit causing session drops across QA environments.", "Database Outage & Performance", "P2"),
            ("Internal TLS/SSL wildcard certificate expiring in 48 hours on intranet portal", "Browser security warning NET::ERR_CERT_DATE_INVALID imminent on *.internal.resolveiq.local unless renewed certificate is deployed.", "SSL Certificates & Backups", "P2"),
            ("Nightly automated database backup job failed on SQL reporting warehouse", "Cron backup script exited with error code 2: No space left on device /mnt/backup_vol02.", "SSL Certificates & Backups", "P2"),
        ],
    },
    "Peripherals": {
        "subcategories": ["Printers & Scanners", "Conference Room AV", "Keyboards, Mice & Headsets", "Badge & Biometric Readers"],
        "samples": [
            ("HP LaserJet Enterprise M611 on 3rd floor jammed with error 13.B9.D2", "Main finance floor network printer (IP 192.168.30.88) shows paper jam in fuser assembly error 13.B9.D2 and print queue has 25 stuck jobs.", "Printers & Scanners", "P3"),
            ("Boardroom Polycom video conferencing camera and HDMI table hub dead", "Executive conference room 5A Polycom Studio bar is not powering on and wireless presentation unit shows No Signal before 11 AM board call.", "Conference Room AV", "P2"),
            ("Wireless headset USB dongle not recognized by Windows audio manager", "Jabra Evolve2 65 headset USB transceiver shows 'Unknown USB Device (Device Descriptor Request Failed)' in Device Manager.", "Keyboards, Mice & Headsets", "P4"),
            ("RFID badge scanner at Server Room Annex door blinking red error", "Biometric and RFID access reader at 2nd floor lab entrance is offline and not reading employee smart cards.", "Badge & Biometric Readers", "P2"),
            ("High-speed document scanner in Legal department leaving vertical black lines", "Fujitsu fi-8170 scanner glass feeder needs maintenance kit replacement; scanned PDF contracts are illegible.", "Printers & Scanners", "P3"),
            ("Request for ergonomic mechanical keyboard and vertical mouse replacement", "Standard membrane keyboard spacebar is broken at workstation 2C-14. Requesting replacement peripheral kit.", "Keyboards, Mice & Headsets", "P4"),
        ],
    },
}

MODIFIERS = [
    ("Happening since this morning at 08:45 AM.", "HQ - Tower A, Floor 3"),
    ("This is blocking my daily deliverables.", "HQ - Tower B, Floor 5"),
    ("Reported from workstation IP 10.24.16.104.", "Indore Campus - Block C"),
    ("Multiple team members in our pod are seeing the exact same behavior.", "HQ - Tower A, Floor 2"),
    ("Tried rebooting twice but the issue persists.", "Remote / Home Office"),
    ("Please advise on troubleshooting steps or assign a technician.", "HQ - Annex Building"),
    ("Critical deadline today, appreciate prompt assistance.", "HQ - Executive Wing"),
    ("Error logs attached from Windows Event Viewer.", "Indore Campus - Lab 4"),
    ("Occurred immediately after automated night maintenance window.", "Data Center Wing"),
    ("Affecting client demonstration environment.", "HQ - Conference Level"),
]

def build_training_corpus():
    rows = []
    random.seed(42)
    idx = 1000
    for category, info in CATEGORY_TEMPLATES.items():
        for subj, desc, subcat, base_prio in info["samples"]:
            for mod_text, loc in MODIFIERS:
                idx += 1
                rows.append({
                    "sample_id": f"SAMPLE-{idx}",
                    "subject": subj,
                    "description": f"{desc} {mod_text}",
                    "full_text": f"{subj}. {desc} {mod_text}",
                    "category": category,
                    "subcategory": subcat,
                    "priority": base_prio,
                    "location": loc,
                })
    random.shuffle(rows)
    csv_path = DATASETS_DIR / "enterprise_it_tickets.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return rows

def train_and_evaluate():
    rows = build_training_corpus()
    texts = [r["full_text"] for r in rows]
    labels = [r["category"] for r in rows]
    priorities = [r["priority"] for r in rows]

    X_train, X_test, y_train, y_test, p_train, p_test = train_test_split(
        texts, labels, priorities, test_size=0.22, random_state=42, stratify=labels
    )

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=5000,
        sublinear_tf=True,
        stop_words="english",
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    models = {
        "Multinomial Naive Bayes": MultinomialNB(alpha=0.35),
        "Logistic Regression": SparseLogisticRegression(C=2.5, lr=0.85, epochs=80),
        "Linear SVM": SparseLinearSVM(C=1.5, lr=0.55, epochs=90),
    }

    metrics_summary = {}
    trained_objects = {}

    for name, clf in models.items():
        clf.fit(X_train_vec, y_train)
        preds = clf.predict(X_test_vec)
        acc = float(accuracy_score(y_test, preds))
        prec, rec, f1, _ = precision_recall_fscore_support(y_test, preds, average="weighted", zero_division=0)
        metrics_summary[name] = {
            "model_name": name,
            "version": "2.4.0",
            "task": "Ticket Category Classification (8-Class)",
            "accuracy": round(acc, 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "trained_samples": len(X_train),
            "test_samples": len(X_test),
            "is_production": name == "Linear SVM",
            "trained_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        }
        trained_objects[name] = clf

    prio_clf = SparseLogisticRegression(C=2.0, lr=0.8, epochs=80)
    prio_clf.fit(X_train_vec, p_train)
    p_preds = prio_clf.predict(X_test_vec)
    p_acc = float(accuracy_score(p_test, p_preds))
    p_prec, p_rec, p_f1, _ = precision_recall_fscore_support(p_test, p_preds, average="weighted", zero_division=0)
    metrics_summary["Priority Hybrid Classifier (LR + Rules)"] = {
        "model_name": "Priority Hybrid Classifier (LR + Rules)",
        "version": "2.4.0",
        "task": "Priority Recommendation (P1-P4)",
        "accuracy": round(p_acc, 4),
        "precision": round(float(p_prec), 4),
        "recall": round(float(p_rec), 4),
        "f1_score": round(float(p_f1), 4),
        "trained_samples": len(X_train),
        "test_samples": len(X_test),
        "is_production": True,
        "trained_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
    }

    with open(ARTIFACTS_DIR / "tfidf_vectorizer.pkl", "wb") as f:
        pickle.dump(vectorizer, f)
    with open(ARTIFACTS_DIR / "category_nb.pkl", "wb") as f:
        pickle.dump(trained_objects["Multinomial Naive Bayes"], f)
    with open(ARTIFACTS_DIR / "category_lr.pkl", "wb") as f:
        pickle.dump(trained_objects["Logistic Regression"], f)
    with open(ARTIFACTS_DIR / "category_svm.pkl", "wb") as f:
        pickle.dump(trained_objects["Linear SVM"], f)
    with open(ARTIFACTS_DIR / "priority_lr.pkl", "wb") as f:
        pickle.dump(prio_clf, f)
    with open(ARTIFACTS_DIR / "evaluation_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics_summary, f, indent=2)

    return metrics_summary
