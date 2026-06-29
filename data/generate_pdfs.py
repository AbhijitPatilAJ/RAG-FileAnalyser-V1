"""
generate_pdfs.py — Generates realistic sample PDF documents for the FileAnalyser RAG demo.

Usage:
    python data/generate_pdfs.py

Output:
    data/Incident_Management_Policy.pdf
    data/Support_Handbook.pdf
"""

import os
import sys
# Force UTF-8 output on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY


# ─── Output paths ─────────────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent
POLICY_PDF = DATA_DIR / "Incident_Management_Policy.pdf"
HANDBOOK_PDF = DATA_DIR / "Support_Handbook.pdf"


# ─── Style helpers ────────────────────────────────────────────────────────────
def get_styles():
    base = getSampleStyleSheet()
    custom = {
        "title": ParagraphStyle(
            "DocTitle", parent=base["Title"],
            fontSize=22, textColor=colors.HexColor("#1a1a2e"),
            spaceAfter=6, alignment=TA_CENTER,
        ),
        "subtitle": ParagraphStyle(
            "DocSubtitle", parent=base["Normal"],
            fontSize=12, textColor=colors.HexColor("#4a4a6a"),
            spaceAfter=4, alignment=TA_CENTER,
        ),
        "h1": ParagraphStyle(
            "H1", parent=base["Heading1"],
            fontSize=15, textColor=colors.HexColor("#1a1a2e"),
            spaceBefore=16, spaceAfter=6,
            borderPad=4,
        ),
        "h2": ParagraphStyle(
            "H2", parent=base["Heading2"],
            fontSize=12, textColor=colors.HexColor("#2d4a8e"),
            spaceBefore=10, spaceAfter=4,
        ),
        "h3": ParagraphStyle(
            "H3", parent=base["Heading3"],
            fontSize=11, textColor=colors.HexColor("#3a5f9e"),
            spaceBefore=8, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "Body", parent=base["Normal"],
            fontSize=10, leading=15, alignment=TA_JUSTIFY,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "Bullet", parent=base["Normal"],
            fontSize=10, leading=14,
            leftIndent=20, spaceAfter=3,
        ),
        "caption": ParagraphStyle(
            "Caption", parent=base["Normal"],
            fontSize=8, textColor=colors.grey,
            alignment=TA_CENTER,
        ),
        "footer_notice": ParagraphStyle(
            "FooterNotice", parent=base["Normal"],
            fontSize=8, textColor=colors.HexColor("#888888"),
            alignment=TA_CENTER, spaceAfter=2,
        ),
    }
    return custom


# ─── Table style ──────────────────────────────────────────────────────────────
TABLE_STYLE = TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, 0), 10),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8f9fa"), colors.white]),
    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
    ("FONTSIZE", (0, 1), (-1, -1), 9),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
])


# ═══════════════════════════════════════════════════════════════════════════════
# DOCUMENT 1: Incident Management Policy
# ═══════════════════════════════════════════════════════════════════════════════
def build_policy():
    s = get_styles()
    doc = SimpleDocTemplate(
        str(POLICY_PDF), pagesize=A4,
        leftMargin=2.5*cm, rightMargin=2.5*cm,
        topMargin=2.5*cm, bottomMargin=2.5*cm
    )
    story = []

    # ── Cover Page ────────────────────────────────────────────────────────────
    story += [
        Spacer(1, 2*cm),
        Paragraph("ACME CORPORATION", s["subtitle"]),
        Spacer(1, 0.5*cm),
        Paragraph("Incident Management Policy", s["title"]),
        Spacer(1, 0.3*cm),
        HRFlowable(width="80%", thickness=2, color=colors.HexColor("#2d4a8e"), spaceAfter=12),
        Paragraph("Document ID: IMP-2024-001 &nbsp;&nbsp;|&nbsp;&nbsp; Version: 3.2 &nbsp;&nbsp;|&nbsp;&nbsp; Classification: Internal", s["subtitle"]),
        Spacer(1, 0.3*cm),
        Paragraph("Effective Date: January 1, 2025 &nbsp;&nbsp;|&nbsp;&nbsp; Review Date: December 31, 2025", s["subtitle"]),
        Spacer(1, 0.3*cm),
        Paragraph("Owner: Head of Site Reliability Engineering", s["subtitle"]),
        Spacer(1, 0.3*cm),
        Paragraph("Approved By: Chief Technology Officer", s["subtitle"]),
        Spacer(1, 2*cm),
        Paragraph(
            "This document defines the standards, procedures, and service level agreements "
            "governing the identification, classification, escalation, and resolution of "
            "technology incidents affecting ACME Corporation's production systems.",
            s["body"]
        ),
        PageBreak(),
    ]

    # ── §1 Purpose and Scope ──────────────────────────────────────────────────
    story += [
        Paragraph("§1. Purpose and Scope", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§1.1 Purpose. This Incident Management Policy establishes a consistent, "
            "repeatable framework for managing technology incidents at ACME Corporation. "
            "The policy ensures that incidents are detected promptly, classified accurately, "
            "assigned to qualified responders, communicated transparently to stakeholders, "
            "and resolved within defined service level agreement (SLA) targets.",
            s["body"]
        ),
        Paragraph(
            "§1.2 Scope. This policy applies to all technology systems, services, and "
            "infrastructure operated by ACME Corporation, including but not limited to: "
            "production application services, customer-facing APIs, data storage systems, "
            "network infrastructure, third-party integrated services, and all supporting "
            "monitoring and observability tooling.",
            s["body"]
        ),
        Paragraph(
            "§1.3 Audience. This policy is mandatory for all Site Reliability Engineers (SREs), "
            "On-Call Engineers, Engineering Managers, and any personnel involved in responding "
            "to or managing technology incidents. All personnel listed must complete annual "
            "certification of this policy.",
            s["body"]
        ),
        Paragraph(
            "§1.4 Exceptions. Exceptions to any provision of this policy require written "
            "approval from the Head of Site Reliability Engineering and must be logged in "
            "the Exception Register (REG-EX-001). No exception may be granted retroactively.",
            s["body"]
        ),
        Spacer(1, 0.5*cm),
    ]

    # ── §2 Severity Classification ─────────────────────────────────────────────
    story += [
        Paragraph("§2. Incident Severity Classification", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§2.1 Classification Framework. All incidents must be assigned a severity level "
            "upon initial triage. Severity determines the urgency of response, the required "
            "acknowledgement time, the resolution target, and the escalation path. The "
            "classification must reflect customer impact, not perceived technical complexity.",
            s["body"]
        ),
    ]

    sev_table_data = [
        ["Severity", "Also Known As", "Definition", "Example"],
        ["SEV-1", "P1 / Critical", "Complete service failure or data loss affecting all or majority of customers", "Payment gateway down; full authentication outage"],
        ["SEV-2", "P2 / High", "Significant degradation affecting a subset of customers or critical feature unavailable", "Checkout intermittently failing for 20% of users"],
        ["SEV-3", "P3 / Medium", "Non-critical feature impaired; workaround available; limited customer impact", "Report generation delayed; non-critical API slow"],
        ["SEV-4", "P4 / Low", "Cosmetic or informational issue; no customer impact; can be planned", "UI misalignment; typo in non-critical message"],
    ]
    sev_table = Table(sev_table_data, colWidths=[2.2*cm, 3*cm, 7*cm, 4*cm])
    sev_table.setStyle(TABLE_STYLE)
    story += [
        sev_table,
        Spacer(1, 0.3*cm),
        Paragraph("Table 1: Incident Severity Classification Matrix", s["caption"]),
        Spacer(1, 0.5*cm),
        Paragraph(
            "§2.2 Reclassification. Severity must be reassessed whenever new information "
            "becomes available. An incident may be upgraded or downgraded at any time by "
            "the Incident Commander. All reclassifications must be logged in the incident "
            "record with justification and timestamp.",
            s["body"]
        ),
        Spacer(1, 0.5*cm),
    ]

    # ── §3 Service Level Agreements ────────────────────────────────────────────
    story += [
        Paragraph("§3. Service Level Agreements (SLAs)", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§3.1 Acknowledgement SLA. The acknowledgement SLA defines the maximum elapsed "
            "time between incident creation (or automated alert firing) and the on-call "
            "engineer confirming they have received and are actively working the incident. "
            "Acknowledgement must be recorded in the incident management system. "
            "The following acknowledgement time targets apply by severity:",
            s["body"]
        ),
    ]

    sla_table_data = [
        ["Severity", "Target Acknowledgement Time", "Target Resolution Time", "SLA Measurement Window"],
        ["SEV-1", "≤ 15 minutes", "≤ 60 minutes", "24×7, all calendar days"],
        ["SEV-2", "≤ 30 minutes", "≤ 4 hours", "24×7, all calendar days"],
        ["SEV-3", "≤ 2 hours", "≤ 24 hours", "Business hours (09:00–18:00 local)"],
        ["SEV-4", "≤ 8 hours", "≤ 5 business days", "Business hours (09:00–18:00 local)"],
    ]
    sla_table = Table(sla_table_data, colWidths=[2.2*cm, 4.5*cm, 4.5*cm, 5*cm])
    sla_table.setStyle(TABLE_STYLE)
    story += [
        sla_table,
        Spacer(1, 0.3*cm),
        Paragraph("Table 2: SLA Targets by Severity — Source: IMP-2024-001 §3.1", s["caption"]),
        Spacer(1, 0.5*cm),
        Paragraph(
            "§3.2 SLA Measurement. SLA compliance is calculated as the percentage of incidents "
            "in a given period where both the acknowledgement SLA and resolution SLA were met. "
            "The target SLA compliance rate for SEV-1 and SEV-2 incidents is 99.5% measured "
            "over any rolling 30-day period. For SEV-3, the target is 97%. For SEV-4, "
            "the target is 95%.",
            s["body"]
        ),
        Paragraph(
            "§3.3 SLA Exclusions. Time during which the incident is blocked on a third-party "
            "vendor response, or during which the customer has been asked to provide "
            "information and has not yet responded, may be excluded from SLA calculation "
            "upon documented approval from an Engineering Manager.",
            s["body"]
        ),
        Paragraph(
            "§3.4 SLA Breach Reporting. Any breach of SEV-1 or SEV-2 SLA targets must be "
            "reported to the Head of SRE within 24 hours of incident closure, with a "
            "preliminary root cause and corrective action plan. A full post-incident review "
            "(PIR) must be completed within 5 business days.",
            s["body"]
        ),
        Spacer(1, 0.5*cm),
    ]

    # ── §4 Escalation Procedures ──────────────────────────────────────────────
    story += [
        Paragraph("§4. Escalation Procedures", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§4.1 Automatic Escalation Triggers. The following conditions require immediate "
            "escalation to the next tier regardless of the SLA clock status:",
            s["body"]
        ),
        Paragraph("• SEV-1 not acknowledged within 5 minutes → Page secondary on-call", s["bullet"]),
        Paragraph("• SEV-1 not acknowledged within 10 minutes → Page Engineering Manager", s["bullet"]),
        Paragraph("• SEV-1 not resolved within 30 minutes → Activate Incident Command structure", s["bullet"]),
        Paragraph("• SEV-2 not acknowledged within 15 minutes → Page secondary on-call", s["bullet"]),
        Paragraph("• SEV-2 not resolved within 2 hours → Notify Engineering Manager", s["bullet"]),
        Paragraph("• Any incident with confirmed data loss → Immediately notify CISO and Legal", s["bullet"]),
        Spacer(1, 0.3*cm),
        Paragraph(
            "§4.2 Escalation Path. The standard escalation hierarchy for production incidents is: "
            "Primary On-Call Engineer → Secondary On-Call Engineer → Engineering Manager → "
            "Head of SRE → CTO → Executive Leadership. Each level must be engaged sequentially "
            "unless the incident involves data loss or regulatory exposure, in which case "
            "Legal and Compliance must be notified concurrently.",
            s["body"]
        ),
        Paragraph(
            "§4.3 Incident Commander Role. For any SEV-1 incident lasting more than 30 minutes, "
            "an Incident Commander (IC) must be designated. The IC is responsible for: "
            "coordinating the response team, managing stakeholder communications, making "
            "go/no-go decisions for remediation actions, and ensuring the incident record "
            "is kept up to date every 15 minutes.",
            s["body"]
        ),
        PageBreak(),
    ]

    # ── §5 Security Controls ───────────────────────────────────────────────────
    story += [
        Paragraph("§5. Security Controls During Incident Response", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§5.1 Access Controls. During incident response, access to production systems "
            "must follow the principle of least privilege. Emergency access grants (break-glass "
            "procedures) require dual approval from an Engineering Manager and the CISO. "
            "All break-glass access events are automatically logged to an immutable audit trail "
            "and reviewed within 24 hours of the incident closure.",
            s["body"]
        ),
        Paragraph(
            "§5.2 Audit Logging. All actions taken on production systems during an incident "
            "must be traceable. Engineers must not disable, suppress, or circumvent audit "
            "logging under any circumstances. Any request to disable security controls or "
            "audit logging during incident response must be escalated to the CISO immediately "
            "and treated as a potential security incident.",
            s["body"]
        ),
        Paragraph(
            "§5.3 Data Handling. Engineers must not copy, export, or retain customer data "
            "outside of authorised production systems during incident response. Personally "
            "identifiable information (PII) must never be included in incident tickets, "
            "chat messages, or post-incident reviews. Redact all PII before sharing. "
            "Violation of this requirement is a disciplinary matter.",
            s["body"]
        ),
        Paragraph(
            "§5.4 Communication Security. All incident communications must use approved, "
            "encrypted channels (corporate Slack, encrypted email, or the approved incident "
            "bridge). Engineers must not discuss incident details on personal devices, "
            "unapproved messaging platforms, or public forums.",
            s["body"]
        ),
        Spacer(1, 0.5*cm),
    ]

    # ── §6 Post-Incident Review ────────────────────────────────────────────────
    story += [
        Paragraph("§6. Post-Incident Review (PIR)", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§6.1 PIR Requirement. A blameless post-incident review is mandatory for all "
            "SEV-1 incidents and for any SEV-2 incident where the resolution SLA was breached. "
            "PIRs are strongly recommended (but not mandatory) for SEV-3 incidents involving "
            "novel failure modes or repeated occurrence.",
            s["body"]
        ),
        Paragraph(
            "§6.2 PIR Timeline. The PIR document must be drafted within 2 business days of "
            "incident closure and reviewed with the team within 5 business days. "
            "Action items identified in the PIR must have assigned owners and due dates, "
            "and must be tracked to completion.",
            s["body"]
        ),
        Paragraph(
            "§6.3 PIR Sections. Every PIR must include: (a) Incident timeline, (b) Customer "
            "impact assessment, (c) Root cause analysis, (d) Contributing factors, "
            "(e) Detection and response assessment against SLAs, (f) Corrective actions with "
            "owners and dates, (g) Lessons learned.",
            s["body"]
        ),
        Spacer(1, 0.5*cm),
    ]

    # ── §7 Communication Templates ─────────────────────────────────────────────
    story += [
        Paragraph("§7. Communication Templates", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph("§7.1 Initial Notification Template (SEV-1 / SEV-2):", s["h2"]),
        Paragraph(
            "<b>INCIDENT NOTIFICATION</b><br/>"
            "Severity: [SEV-1 / SEV-2]<br/>"
            "Status: [Investigating / Mitigating / Resolved]<br/>"
            "Impact: [Brief description of customer-facing impact]<br/>"
            "Start Time: [UTC timestamp]<br/>"
            "Next Update: [UTC timestamp, max 30 min]<br/>"
            "Incident Commander: [Name]",
            s["body"]
        ),
        Paragraph("§7.2 Update Cadence. SEV-1 status updates must be posted every 15 minutes. "
                  "SEV-2 updates every 30 minutes. All updates must be posted to the "
                  "#incidents-live Slack channel and the status page.", s["body"]),
        Spacer(1, 1*cm),
        Paragraph("— END OF DOCUMENT —", s["caption"]),
        Paragraph("IMP-2024-001 v3.2 | ACME Corporation Internal | Do Not Distribute", s["footer_notice"]),
    ]

    doc.build(story)
    print(f"[OK] Created: {POLICY_PDF}")


# ═══════════════════════════════════════════════════════════════════════════════
# DOCUMENT 2: Support Handbook
# ═══════════════════════════════════════════════════════════════════════════════
def build_handbook():
    s = get_styles()
    doc = SimpleDocTemplate(
        str(HANDBOOK_PDF), pagesize=A4,
        leftMargin=2.5*cm, rightMargin=2.5*cm,
        topMargin=2.5*cm, bottomMargin=2.5*cm
    )
    story = []

    # ── Cover Page ────────────────────────────────────────────────────────────
    story += [
        Spacer(1, 2*cm),
        Paragraph("ACME CORPORATION", s["subtitle"]),
        Spacer(1, 0.5*cm),
        Paragraph("Support Operations Handbook", s["title"]),
        Spacer(1, 0.3*cm),
        HRFlowable(width="80%", thickness=2, color=colors.HexColor("#2d4a8e"), spaceAfter=12),
        Paragraph("Document ID: SOH-2024-002 &nbsp;&nbsp;|&nbsp;&nbsp; Version: 2.1 &nbsp;&nbsp;|&nbsp;&nbsp; For Internal Use Only", s["subtitle"]),
        Spacer(1, 0.3*cm),
        Paragraph("Maintained By: Support Operations Team", s["subtitle"]),
        Spacer(1, 2*cm),
        Paragraph(
            "This handbook is the practical companion to the Incident Management Policy "
            "(IMP-2024-001). It contains day-to-day operating procedures, terminology "
            "definitions, on-call responsibilities, and reference information for "
            "engineers working support rotations.",
            s["body"]
        ),
        PageBreak(),
    ]

    # ── §1 Terminology and Aliases ─────────────────────────────────────────────
    story += [
        Paragraph("§1. Terminology and Aliases (Lexicon)", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§1.1 Overview. Different teams, tools, and historical documents use different "
            "terms for the same concepts. This section defines the canonical ACME terminology "
            "and provides a complete alias reference. All personnel should use the canonical "
            "terms in official documentation, but should be familiar with all aliases "
            "when reading legacy documents or communicating with external teams.",
            s["body"]
        ),
        Paragraph("§1.2 Severity Aliases:", s["h2"]),
    ]

    lex_table_data = [
        ["Canonical Term", "Common Aliases", "Meaning"],
        ["SEV-1", "P1, Priority 1, Critical, S1, Sev1", "Highest severity — immediate response required 24×7"],
        ["SEV-2", "P2, Priority 2, High, S2, Sev2", "High severity — urgent response required 24×7"],
        ["SEV-3", "P3, Priority 3, Medium, S3, Sev3", "Medium severity — response within business hours"],
        ["SEV-4", "P4, Priority 4, Low, S4, Sev4", "Low severity — planned response acceptable"],
    ]
    lex_table = Table(lex_table_data, colWidths=[3*cm, 5.5*cm, 7.5*cm])
    lex_table.setStyle(TABLE_STYLE)
    story += [
        lex_table,
        Spacer(1, 0.3*cm),
        Paragraph("Table 3: Severity Term Aliases — Source: SOH-2024-002 §1.2", s["caption"]),
        Spacer(1, 0.5*cm),
    ]

    story += [
        Paragraph("§1.3 Action Aliases:", s["h2"]),
    ]

    action_table_data = [
        ["Canonical Term", "Common Aliases", "Definition"],
        ["Acknowledge (Ack)", "Ack, Acked, ACK, Acknowledged", "Engineer confirms receipt and is actively working the incident"],
        ["Escalate", "Escalated, Escalation, Page up", "Route to next tier due to time breach or complexity"],
        ["Mitigate", "Mitigated, Mitigation", "Reduce customer impact without full resolution"],
        ["Resolve", "Resolved, Fix, Fixed, TTR", "Incident is fully remediated; service restored"],
        ["Post-Incident Review", "PIR, Postmortem, Post-Mortem, Retro", "Blameless review of what happened and how to prevent recurrence"],
        ["Mean Time to Acknowledge", "MTTA, TTA, Time-to-Ack", "Average time from alert to engineer acknowledgement"],
        ["Mean Time to Resolve", "MTTR, TTR, Time-to-Resolve", "Average time from alert to full resolution"],
    ]
    action_table = Table(action_table_data, colWidths=[4*cm, 4.5*cm, 7.5*cm])
    action_table.setStyle(TABLE_STYLE)
    story += [
        action_table,
        Spacer(1, 0.3*cm),
        Paragraph("Table 4: Action Term Aliases — Source: SOH-2024-002 §1.3", s["caption"]),
        Spacer(1, 0.5*cm),
        Paragraph(
            "§1.4 Important Note on P1/SEV-1 Equivalence. Throughout all ACME documentation "
            "and tooling, the terms P1 and SEV-1 are completely equivalent and "
            "interchangeable. Externally sourced playbooks and vendor documentation often "
            "use P1; ACME's internal canonical term is SEV-1. Engineers should treat any "
            "reference to P1 as SEV-1 with identical urgency and SLA requirements.",
            s["body"]
        ),
        Spacer(1, 0.5*cm),
    ]

    # ── §2 On-Call Responsibilities ────────────────────────────────────────────
    story += [
        Paragraph("§2. On-Call Responsibilities", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§2.1 On-Call Availability. The primary on-call engineer must maintain "
            "continuous availability during their on-call shift, including weekends and "
            "public holidays. 'Availability' means: able to acknowledge a page within "
            "5 minutes and be actively engaged within 10 minutes.",
            s["body"]
        ),
        Paragraph(
            "§2.2 Primary Responsibilities. The primary on-call engineer is responsible for: "
            "(a) Acknowledging all pages within SLA, (b) Initial triage and severity assignment, "
            "(c) Engaging additional resources as needed, (d) Keeping the incident record "
            "updated, (e) Notifying stakeholders per communication templates.",
            s["body"]
        ),
        Paragraph(
            "§2.3 Handoff Procedure. On-call shifts handover at 09:00 local time on Mondays. "
            "The outgoing engineer must brief the incoming engineer on any open incidents, "
            "known risks, and ongoing investigations. A handoff note must be posted in "
            "#oncall-handoff within 30 minutes of shift start.",
            s["body"]
        ),
        Spacer(1, 0.5*cm),
    ]

    # ── §3 Incident Response Procedures ───────────────────────────────────────
    story += [
        Paragraph("§3. Step-by-Step Incident Response Procedures", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph("§3.1 Receiving an Alert:", s["h2"]),
        Paragraph("Step 1: Acknowledge the page in PagerDuty within the SLA window", s["bullet"]),
        Paragraph("Step 2: Open the incident management system and create/confirm the incident record", s["bullet"]),
        Paragraph("Step 3: Assess initial severity based on the monitoring alert and customer reports", s["bullet"]),
        Paragraph("Step 4: Post initial notification to #incidents-live Slack channel", s["bullet"]),
        Paragraph("Step 5: Begin investigation using standard runbooks for the affected service", s["bullet"]),
        Spacer(1, 0.3*cm),
        Paragraph("§3.2 Escalation Decision Tree:", s["h2"]),
        Paragraph("→ Is this a SEV-1? → Yes → Page Engineering Manager immediately after ack", s["bullet"]),
        Paragraph("→ Have you not resolved after 30 min on SEV-1? → Activate IC structure", s["bullet"]),
        Paragraph("→ Is there data loss? → Page CISO immediately regardless of severity", s["bullet"]),
        Paragraph("→ Is this a security incident? → Follow Security Incident Response Plan (SIRP-001)", s["bullet"]),
        Paragraph("→ Unsure of severity? → Default to higher severity; downgrade later if needed", s["bullet"]),
        Spacer(1, 0.5*cm),
    ]

    # ── §4 Metrics and Reporting ───────────────────────────────────────────────
    story += [
        Paragraph("§4. Metrics Reference", s["h1"]),
        HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc"), spaceAfter=8),
        Paragraph(
            "§4.1 Key Metrics. The following metrics are reported weekly to Engineering "
            "leadership and monthly to the CTO:",
            s["body"]
        ),
    ]

    metrics_table_data = [
        ["Metric", "Formula", "Target"],
        ["MTTA (SEV-1)", "AVG(ack_time_mins) for SEV-1 in period", "≤ 15 minutes"],
        ["MTTA (SEV-2)", "AVG(ack_time_mins) for SEV-2 in period", "≤ 30 minutes"],
        ["MTTR (SEV-1)", "AVG(resolve_time_mins) for SEV-1 in period", "≤ 60 minutes"],
        ["MTTR (SEV-2)", "AVG(resolve_time_mins) for SEV-2 in period", "≤ 240 minutes"],
        ["SLA Compliance", "COUNT(within_sla) / COUNT(total) × 100", "≥ 99.5% for SEV-1/2"],
        ["Incident Volume", "COUNT(*) by severity in period", "Tracked; no hard target"],
    ]
    metrics_table = Table(metrics_table_data, colWidths=[4.5*cm, 6*cm, 5.5*cm])
    metrics_table.setStyle(TABLE_STYLE)
    story += [
        metrics_table,
        Spacer(1, 0.3*cm),
        Paragraph("Table 5: Key Incident Metrics — Source: SOH-2024-002 §4.1", s["caption"]),
        Spacer(1, 0.5*cm),
        Paragraph(
            "§4.2 Weekly Report Format. Every Monday by 10:00, the on-call team lead must "
            "publish the Weekly Incident Report to #engineering-metrics. The report must include: "
            "total incident count by severity, MTTA and MTTR by severity, SLA compliance "
            "percentage, top 3 incident categories, and any open action items from PIRs.",
            s["body"]
        ),
        Spacer(1, 1*cm),
        Paragraph("— END OF DOCUMENT —", s["caption"]),
        Paragraph("SOH-2024-002 v2.1 | ACME Corporation Internal | Do Not Distribute", s["footer_notice"]),
    ]

    doc.build(story)
    print(f"[OK] Created: {HANDBOOK_PDF}")


# ─── Main ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating sample PDF documents...")
    build_policy()
    build_handbook()
    print("\n[DONE] All PDFs generated successfully!")
    print(f"   -> {POLICY_PDF}")
    print(f"   -> {HANDBOOK_PDF}")
