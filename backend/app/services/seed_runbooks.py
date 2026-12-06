"""Idempotently add practical beginner-to-advanced support runbooks."""
from pathlib import Path
from ..core.config import settings
from ..database.session import fetch_one, get_db_connection
from .kb_service import ingest_knowledge_document

RUNBOOKS = [
("KB-101", "IT Support Fundamentals: Ticket Lifecycle and First Response", "IT Fundamentals", """LEVEL: BEGINNER
PURPOSE
Understand the service desk workflow before troubleshooting.

KEY TERMS
Incident: an unplanned interruption or reduction in quality of an IT service.
Service request: a standard request such as software access or equipment.
Ticket: the recorded work item used to track ownership, communication and outcome.
Impact: how many users or business services are affected. Urgency: how quickly action is needed.
Priority: the handling order calculated from impact and urgency under local policy.

FIRST-RESPONSE CHECKLIST
1. Read the subject and full description; do not rely on the subject alone.
2. Confirm the requester, callback method, location, device and affected service.
3. Ask when the issue started and whether anything changed immediately beforehand.
4. Establish scope: one user, one team, one site, or multiple sites.
5. Record exact error text and timestamps. Ask for a screenshot when appropriate; redact secrets.
6. Set category, impact, urgency and priority using the organisation's matrix.
7. Assign an owner, communicate the next update time and document every action.
8. Resolve only after testing with the user and recording the fix.

GOOD TICKET NOTES
Write facts, timestamps, tests and outcomes. Avoid passwords, personal secrets, blame or vague notes such as “fixed”.

ESCALATE when a widespread outage, suspected security incident, data loss, safety risk or high-priority service is involved. Follow the incident commander or security team's instructions."""),
("KB-102", "Windows Workstation Troubleshooting: Connectivity, Performance and Updates", "Hardware and Windows", """LEVEL: BEGINNER TO INTERMEDIATE
PURPOSE
A safe checklist for common Windows 10/11 workstation issues.

INITIAL TRIAGE
1. Confirm device name, Windows version, user, location and whether other users are affected.
2. Ask for the exact symptom, start time and recent changes (updates, new peripherals or software).
3. Check power, cables, docking station, Wi-Fi/Ethernet and monitor input.

NETWORK CHECKS
1. Confirm Airplane mode is off and the correct network is selected.
2. Run ipconfig /all and note whether the device has a valid address and gateway.
3. Run ping to the default gateway, then a known approved internal host.
4. Use nslookup for an approved internal hostname to distinguish DNS from connectivity.
5. Compare with a known-good device. Do not change DNS or proxy settings without approval.

PERFORMANCE CHECKS
1. Open Task Manager and review CPU, memory and disk utilisation.
2. Identify the process consuming resources; capture evidence before ending a process.
3. Check free disk space and Windows Update status.
4. Restart only after saving user work and confirming business impact.

SAFE REMEDIATION
Use approved updates, vendor drivers and endpoint-management tools. Do not disable antivirus, firewall or device encryption to “test” a problem.

ESCALATION
Escalate recurring blue screens, suspected malware, failing storage, BitLocker recovery loops or multiple affected users. Attach event timestamps and relevant error codes."""),
("KB-103", "Networking Essentials: IP, DNS, DHCP, Wi-Fi and VPN", "Network", """LEVEL: BEGINNER TO INTERMEDIATE
PURPOSE
Learn the basic network path and isolate common connectivity failures.

CONCEPTS
IP address identifies a device on a network. Default gateway routes traffic outside the local subnet. DNS translates names to IP addresses. DHCP leases network settings automatically. VPN creates an authenticated encrypted connection to an organisation's network.

DIAGNOSTIC ORDER
1. Check physical link or Wi-Fi association.
2. Inspect IP address, subnet mask, gateway and DNS using ipconfig /all (Windows) or ip addr and resolvectl status (Linux).
3. Test the gateway with ping where permitted.
4. Test name resolution with nslookup or dig.
5. Compare access by IP and by hostname to isolate DNS issues.
6. For VPN, confirm internet access first, then client version, sign-in/MFA status and approved connection profile.
7. Record exact timestamps, error codes, network name and whether the issue is site-wide.

COMMON SYMPTOMS
169.254.x.x on Windows often indicates DHCP did not provide a lease. Host reachable by IP but not name suggests DNS. VPN connected but internal app unavailable may be routing, access policy or application-side.

DO NOT
Do not expose internal IP plans publicly, bypass VPN controls, share MFA codes, or change production firewall/DNS settings without change approval.

ESCALATE
Escalate suspected routing loops, certificate failures, widespread packet loss or a site-wide outage to the network team."""),
("KB-104", "Identity and Access: Passwords, MFA, SSO and Account Lockouts", "Account and Access", """LEVEL: BEGINNER TO INTERMEDIATE
PURPOSE
Resolve common identity issues while protecting accounts.

TRIAGE
1. Verify the requester using the approved identity-verification procedure.
2. Identify the affected application, username, error message and time of failure.
3. Determine whether the problem affects one application or all single-sign-on applications.
4. Check approved identity-provider status and account lockout state.

MFA TROUBLESHOOTING
1. Confirm the user has the registered device and correct time/date settings.
2. Check whether a new phone, lost device or number change is involved.
3. Use only the organisation's approved MFA reset/recovery workflow after identity verification.
4. Never ask for or accept a one-time passcode, push approval, password or recovery code.

ACCESS REQUESTS
Confirm manager/application-owner approval, role, least-privilege need and expiry date. Record approver and ticket reference. Remove temporary access when it expires.

ESCALATE
Report unexpected MFA prompts, suspected account takeover, impossible-travel alerts or privileged-account lockouts to security immediately. Preserve evidence; do not delete alerts."""),
("KB-105", "Email and Collaboration: Outlook, Mail Flow, Calendar and Teams", "Email and Collaboration", """LEVEL: INTERMEDIATE
PURPOSE
Troubleshoot common email and collaboration problems.

TRIAGE
1. Determine if the issue is sending, receiving, search, calendar, meeting join or presence.
2. Check whether webmail and desktop client show the same symptom.
3. Capture the sender/recipient domain, timestamp, bounce-back text and message ID where available. Do not collect message contents unnecessarily.
4. Check service health and known incidents before changing the client.

CLIENT CHECKS
Confirm network connectivity, account sign-in, client updates and mailbox storage. Test a new browser session for webmail if policy allows. For calendar issues, compare time zone, permissions and delegate settings.

MAIL FLOW
Use approved message-trace tools and inspect delivery status, quarantine and transport rules. Do not release suspicious messages without security review.

TEAMS / MEETINGS
Check device selection, microphone/camera permissions, client version and network quality. Test with an approved test call.

ESCALATE
Escalate organisation-wide mail-flow delays, suspected phishing, data leakage, tenant-wide service degradation or repeated authentication failures."""),
("KB-106", "Endpoint Security: Phishing, Malware Alerts and Lost Devices", "Cybersecurity", """LEVEL: INTERMEDIATE TO ADVANCED
PURPOSE
Respond safely to endpoint and phishing alerts. Follow the incident response policy; this guide does not replace the security team's authority.

PHISHING REPORT
1. Tell the user not to click, reply, forward externally or open attachments.
2. Preserve the original message using the approved reporting button or security mailbox.
3. Record sender, subject, received time, URLs/domains and affected recipients.
4. If credentials were entered, notify security immediately and use the approved credential-reset/session-revocation process.

ENDPOINT ALERT
1. Record device identifier, user, alert name, detection time and severity.
2. Do not delete files, clear logs or run unapproved cleanup tools.
3. Isolate the endpoint only when authorised by the incident response playbook or security team.
4. Preserve EDR evidence and follow containment instructions.

LOST DEVICE
Report immediately. Security/IT should assess device encryption, MDM status, last check-in and remote lock/wipe authority. Do not promise recovery or wipe without approval.

COMMUNICATION
Use the incident channel; share indicators only with authorised responders. Do not paste secrets, tokens or personal data into general chat.

ESCALATE IMMEDIATELY for ransomware indicators, confirmed credential theft, lateral movement, data exfiltration or multiple affected endpoints."""),
("KB-107", "Linux Server Operations: Services, Logs, Storage and Permissions", "Servers and Linux", """LEVEL: INTERMEDIATE
PURPOSE
Perform safe first-line Linux server diagnostics.

BASELINE
Record hostname, environment (development/test/production), time zone, recent change and business service. Confirm maintenance window and access approval.

HEALTH CHECKS
- uptime and top: load and process activity.
- free -h: memory availability.
- df -h and df -i: filesystem space and inode usage.
- systemctl status SERVICE: service state.
- journalctl -u SERVICE --since '30 minutes ago': relevant service logs.
- ss -lntp: listening TCP sockets (use approved privilege level).

SAFE WORKFLOW
1. Capture baseline output before making changes.
2. Check logs around the reported timestamp.
3. Verify dependencies, disk space, certificate expiry and recent deployments.
4. Restart a service only with change/incident authority and after impact assessment.
5. Validate health endpoint, logs and user-facing function after remediation.

PERMISSIONS
Use least privilege. Avoid chmod -R 777, broad ownership changes or editing production config without peer review and backup.

ESCALATE
Escalate kernel panic, filesystem corruption, repeated OOM kills, unknown privileged processes or production-wide degradation."""),
("KB-108", "Cloud and Container Operations: Monitoring, Deployments and Rollback", "Cloud and DevOps", """LEVEL: ADVANCED
PURPOSE
A controlled first-response checklist for cloud-hosted services and containers.

OBSERVABILITY
Correlate metrics, logs and traces using a shared time window and request/correlation ID. Review error rate, latency percentiles, saturation, availability and recent deployment markers.

CLOUD TRIAGE
1. Confirm provider region, account/project, environment and affected service.
2. Check provider service-health notices and internal status page.
3. Review load balancer target health, autoscaling events, quota limits, network policy and identity permissions.
4. Compare healthy and unhealthy instances without exposing credentials or customer data.

CONTAINER TRIAGE
Use approved read-only commands such as kubectl get pods, kubectl describe pod and kubectl logs for the relevant namespace. Check readiness/liveness failures, restarts, resource limits, image version, secrets/config references and dependency health. Never print secret values into tickets.

DEPLOYMENT / ROLLBACK
Confirm change record, deployment version, blast radius and rollback criteria. Roll back only with release-owner approval and the documented procedure. Verify traffic, error rate and data integrity after rollback.

RESILIENCE
Review backup age, restore-test evidence, recovery time objective (RTO) and recovery point objective (RPO). A backup is not proven until restore has been tested.

ESCALATE
Escalate multi-zone failures, data integrity risk, exhausted quotas, security boundary changes or customer-impacting production incidents to the service owner and incident lead."""),
("KB-109", "Major Incident Management: Severity, Communications, RCA and Problem Management", "IT Service Management", """LEVEL: ADVANCED
PURPOSE
Coordinate high-impact incidents and reduce recurrence.

MAJOR INCIDENT ACTIVATION
1. Declare severity using the approved impact/urgency matrix.
2. Assign incident commander, technical lead, communications lead and scribe.
3. Create a shared timeline and one authoritative incident channel.
4. State known impact, affected services, workaround and next update time. Mark unknowns clearly.

WORKING RHYTHM
Maintain timestamped updates: observation, action, owner, result and next step. Separate confirmed facts from hypotheses. Track dependencies and decisions. Avoid speculative root-cause statements during restoration.

RESTORATION
Prioritise safe service restoration. Use a tested workaround or rollback where authorised. Validate with monitoring and affected users before declaring recovery.

POST-INCIDENT REVIEW
Within the organisation's target window, document customer/business impact, detection timeline, contributing factors, what worked, what failed and measurable corrective actions with owners and due dates. Use blameless language.

RCA AND PROBLEM MANAGEMENT
Distinguish trigger from root/contributing causes. Use evidence, timelines and change history. Track permanent fixes separately from temporary workarounds. Review repeat incidents and known errors.

METRICS
Track mean time to acknowledge (MTTA), mean time to restore (MTTR), recurrence rate, SLA attainment, change failure rate and action-item closure.

SECURITY / PRIVACY
Follow legal, regulatory and internal notification requirements. Share only approved information with stakeholders."""),
]

def seed_support_runbooks() -> int:
    """Add missing starter runbooks without overwriting existing documents."""
    added = 0
    settings.KB_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    for code, title, category, content in RUNBOOKS:
        with get_db_connection() as conn:
            existing = fetch_one(conn, "SELECT id FROM knowledge_documents WHERE doc_code = ?", (code,))
        if existing:
            continue
        path = settings.KB_DOCS_DIR / f"{code}_{title.lower().replace(' ', '_').replace(':', '').replace(',', '')[:48]}.txt"
        path.write_text(content, encoding="utf-8")
        ingest_knowledge_document(code, title, category, path, uploaded_by=1)
        added += 1
    return added
