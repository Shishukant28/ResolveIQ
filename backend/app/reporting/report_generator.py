"""ResolveIQ AI reporting engine: detailed complaint registers and visual PDF/Excel reports."""
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from collections import Counter
import re

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.chart import BarChart, DoughnutChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether)
from reportlab.graphics.shapes import Drawing, String
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie

from ..core.config import settings
from ..database.session import fetch_all, get_db_connection

REPORT_TITLES = {
    "ticket_management": "Enterprise Ticket Management & Complaint Register",
    "sla_performance": "SLA Compliance, Response & Breach Analysis Report",
    "department_performance": "Department Incident Volume & Performance Report",
    "nlp_analytics": "NLP Classification, Sentiment & Confidence Analytics Report",
    "duplicate_issues": "Duplicate Incident Detection & Consolidation Report",
    "ai_model_evaluation": "AI / ML Model Registry & Comparative Benchmark Report",
}

# These fields form the full complaint register included in every export.
COMPLAINT_HEADERS = [
    "Ticket #", "Subject", "Complaint Description", "Category", "Subcategory",
    "Department", "Requester", "Requester Email", "Assigned Agent", "Affected Device",
    "Location", "Impact", "Urgency", "Priority", "Status", "SLA Status",
    "AI Category", "AI Subcategory", "AI Priority", "AI Confidence %", "Sentiment",
    "AI Summary", "Response Due", "Resolution Due", "First Responded At",
    "Resolved At", "Closed At", "Resolution Notes", "Escalated", "Created At", "Updated At"
]


def _filtered_ticket_rows(category_filter=None, department_filter=None):
    sql = """
        SELECT t.*, req.full_name AS requester_name, req.email AS requester_email,
               ag.full_name AS agent_name
        FROM tickets t
        LEFT JOIN users req ON req.id = t.requester_id
        LEFT JOIN users ag ON ag.id = t.assigned_agent_id
        WHERE 1=1
    """
    params = []
    if category_filter and category_filter != "All":
        sql += " AND t.category_name = ?"
        params.append(category_filter)
    if department_filter and department_filter != "All":
        sql += " AND t.department_name = ?"
        params.append(department_filter)
    sql += " ORDER BY t.created_at DESC, t.id DESC"
    with get_db_connection() as conn:
        return fetch_all(conn, sql, tuple(params))


def _complaint_values(r):
    return [
        r["ticket_number"], r["subject"], r["description"], r["category_name"], r["subcategory"],
        r["department_name"], r["requester_name"] or "Unknown", r["requester_email"] or "",
        r["agent_name"] or "Unassigned", r["affected_device"], r["location"], r["impact"],
        r["urgency"], r["priority"], r["status"], r["sla_status"], r["ai_category"] or "",
        r["ai_subcategory"] or "", r["ai_priority"] or "", round((r["ai_confidence"] or 0) * 100, 1),
        r["ai_sentiment"] or "", r["ai_summary"] or "", r["response_due_at"], r["resolution_due_at"],
        r["first_responded_at"] or "", r["resolved_at"] or "", r["closed_at"] or "",
        r["resolution_notes"] or "", "Yes" if r["is_escalated"] else "No", r["created_at"], r["updated_at"]
    ]


def _analytics(tickets):
    statuses = Counter(r["status"] or "Unknown" for r in tickets)
    categories = Counter(r["category_name"] or "Uncategorized" for r in tickets)
    priorities = Counter(r["priority"] or "Unknown" for r in tickets)
    departments = Counter(r["department_name"] or "Unassigned" for r in tickets)
    months = Counter((r["created_at"] or "Unknown")[:7] for r in tickets)
    total = len(tickets)
    resolved = sum(v for k, v in statuses.items() if k in ("RESOLVED", "CLOSED"))
    active = total - resolved
    return {
        "total": total, "resolved": resolved, "active": active,
        "resolution_rate": round(resolved * 100 / total, 1) if total else 0,
        "escalated": sum(1 for r in tickets if r["is_escalated"]),
        "sla_breached": sum(1 for r in tickets if r["sla_status"] == "BREACHED"),
        "statuses": statuses, "categories": categories, "priorities": priorities,
        "departments": departments, "months": months,
    }


def query_report_rows(report_type: str, category_filter=None, department_filter=None) -> Tuple[List[str], List[List[Any]]]:
    tickets = _filtered_ticket_rows(category_filter, department_filter)
    if report_type == "ticket_management":
        return COMPLAINT_HEADERS, [_complaint_values(r) for r in tickets]
    if report_type == "sla_performance":
        headers = ["Ticket #", "Subject", "Priority", "Category", "Department", "Status", "SLA Status", "Response Due", "Resolution Due", "First Response", "Resolved At"]
        return headers, [[r["ticket_number"], r["subject"], r["priority"], r["category_name"], r["department_name"], r["status"], r["sla_status"], r["response_due_at"], r["resolution_due_at"], r["first_responded_at"], r["resolved_at"]] for r in tickets]
    if report_type == "department_performance":
        headers = ["Department", "Total Complaints", "Open/Active", "Resolved/Closed", "Critical (P1)", "Escalated"]
        grouped = {}
        for r in tickets:
            d = grouped.setdefault(r["department_name"], {"total": 0, "active": 0, "resolved": 0, "critical": 0, "escalated": 0})
            d["total"] += 1
            d["resolved"] += r["status"] in ("RESOLVED", "CLOSED")
            d["active"] += r["status"] not in ("RESOLVED", "CLOSED")
            d["critical"] += r["priority"] == "P1"
            d["escalated"] += bool(r["is_escalated"])
        return headers, [[k, v["total"], v["active"], v["resolved"], v["critical"], v["escalated"]] for k, v in sorted(grouped.items(), key=lambda x: -x[1]["total"])]
    if report_type == "nlp_analytics":
        headers = ["Ticket #", "Subject", "AI Category", "AI Subcategory", "Confidence %", "AI Priority", "Sentiment", "AI Summary"]
        return headers, [[r["ticket_number"], r["subject"], r["ai_category"] or "", r["ai_subcategory"] or "", round((r["ai_confidence"] or 0) * 100, 1), r["ai_priority"] or "", r["ai_sentiment"] or "", r["ai_summary"] or ""] for r in tickets]
    if report_type == "duplicate_issues":
        headers = ["Match ID", "Source Ticket", "Matched Ticket", "Similarity Score %", "Review Status", "Detected At"]
        with get_db_connection() as conn:
            sql = """SELECT dm.id, t1.ticket_number src_num, t2.ticket_number mat_num, dm.similarity_score, dm.status, dm.created_at
                     FROM duplicate_matches dm JOIN tickets t1 ON dm.source_ticket_id=t1.id JOIN tickets t2 ON dm.matched_ticket_id=t2.id WHERE 1=1"""
            params = []
            if category_filter and category_filter != "All":
                sql += " AND t1.category_name=?"; params.append(category_filter)
            if department_filter and department_filter != "All":
                sql += " AND t1.department_name=?"; params.append(department_filter)
            rows = fetch_all(conn, sql + " ORDER BY dm.similarity_score DESC", tuple(params))
        return headers, [[r["id"], r["src_num"], r["mat_num"], round(r["similarity_score"] * 100, 1), r["status"], r["created_at"]] for r in rows]
    if report_type == "ai_model_evaluation":
        headers = ["Model Name", "Version", "Task", "Accuracy %", "Precision %", "Recall %", "F1-Score %", "Role"]
        with get_db_connection() as conn:
            rows = fetch_all(conn, "SELECT * FROM model_registry ORDER BY id ASC")
        return headers, [[r["model_name"], r["version"], r["task"], round(r["accuracy"]*100, 2), round(r["precision_score"]*100, 2), round(r["recall_score"]*100, 2), round(r["f1_score"]*100, 2), "PRODUCTION" if r["is_production"] else "BENCHMARK"] for r in rows]
    raise ValueError(f"Unknown report type: {report_type}")


def _pdf_chart(title, labels, values, chart_type="bar"):
    drawing = Drawing(340, 175)
    if not labels:
        drawing.add(String(170, 80, "No data available", textAnchor="middle", fontSize=9))
        return drawing
    if chart_type == "pie":
        chart = Pie()
        chart.x, chart.y, chart.width, chart.height = 85, 12, 155, 140
        chart.data = [max(0, float(v)) for v in values]
        chart.labels = [str(x)[:18] for x in labels]
        chart.sideLabels = True
        chart.slices.strokeWidth = 0.5
        drawing.add(chart)
    else:
        chart = VerticalBarChart()
        chart.x, chart.y, chart.width, chart.height = 38, 28, 280, 115
        chart.data = [list(values)]
        chart.categoryAxis.categoryNames = [str(x)[:13] for x in labels]
        chart.categoryAxis.labels.fontSize = 7
        chart.valueAxis.labels.fontSize = 7
        chart.valueAxis.valueMin = 0
        chart.valueAxis.valueMax = max(values or [1]) * 1.2 or 1
        chart.valueAxis.valueStep = max(1, int(chart.valueAxis.valueMax / 4))
        chart.barWidth = min(22, 220 / max(1, len(labels)))
        chart.groupSpacing = 8
        drawing.add(chart)
    drawing.add(String(170, 160, title, textAnchor="middle", fontSize=9, fillColor=colors.HexColor("#0F172A")))
    return drawing


def _pdf_complaint_register(tickets, elements, styles):
    elements.append(PageBreak())
    elements.append(Paragraph("Complete Complaint Register", styles["Heading2"]))
    elements.append(Paragraph("Every complaint matching the selected filters, including its description, requester, assignment, impact, priority, SLA, AI assessment and resolution notes.", styles["Normal"]))
    elements.append(Spacer(1, 8))
    label_style = ParagraphStyle("label", parent=styles["Normal"], fontSize=7, leading=9, textColor=colors.HexColor("#475569"))
    value_style = ParagraphStyle("value", parent=styles["Normal"], fontSize=7, leading=9, wordWrap="CJK")
    for r in tickets:
        fields = [
            ("Ticket", r["ticket_number"]), ("Subject", r["subject"]), ("Description", r["description"]),
            ("Category / Subcategory", f'{r["category_name"]} / {r["subcategory"]}'),
            ("Department", r["department_name"]), ("Requester", f'{r["requester_name"] or "Unknown"} ({r["requester_email"] or ""})'),
            ("Assigned Agent", r["agent_name"] or "Unassigned"), ("Affected Device / Location", f'{r["affected_device"]} / {r["location"]}'),
            ("Impact / Urgency", f'{r["impact"]} / {r["urgency"]}'), ("Priority / Status", f'{r["priority"]} / {r["status"]}'),
            ("SLA Status", r["sla_status"]), ("AI Assessment", f'{r["ai_category"] or "-"} / {r["ai_subcategory"] or "-"}; priority {r["ai_priority"] or "-"}; confidence {round((r["ai_confidence"] or 0)*100,1)}%; sentiment {r["ai_sentiment"] or "-"}'),
            ("AI Summary", r["ai_summary"] or "-"), ("Response Due", r["response_due_at"]),
            ("Resolution Due", r["resolution_due_at"]), ("First Response / Resolved / Closed", " / ".join(str(r[k] or "-") for k in ("first_responded_at", "resolved_at", "closed_at"))),
            ("Resolution Notes", r["resolution_notes"] or "Not resolved yet"), ("Escalated", "Yes" if r["is_escalated"] else "No"),
            ("Created / Updated", f'{r["created_at"]} / {r["updated_at"]}')
        ]
        data = [[Paragraph(str(k), label_style), Paragraph(str(v or "-"), value_style)] for k, v in fields]
        t = Table(data, colWidths=[125, 650], hAlign="LEFT")
        t.setStyle(TableStyle([("BACKGROUND", (0,0),(0,-1), colors.HexColor("#E2E8F0")), ("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#CBD5E1")), ("VALIGN",(0,0),(-1,-1),"TOP"), ("LEFTPADDING",(0,0),(-1,-1),5), ("RIGHTPADDING",(0,0),(-1,-1),5), ("TOPPADDING",(0,0),(-1,-1),3), ("BOTTOMPADDING",(0,0),(-1,-1),3)]))
        elements.append(KeepTogether([t, Spacer(1, 10)]))


def generate_pdf_report(report_type: str, category_filter=None, department_filter=None) -> Path:
    headers, data_rows = query_report_rows(report_type, category_filter, department_filter)
    tickets = _filtered_ticket_rows(category_filter, department_filter)
    stats = _analytics(tickets)
    title = REPORT_TITLES.get(report_type, "ResolveIQ AI Operational Report")
    settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = settings.REPORTS_DIR / f"ResolveIQ_{report_type}.pdf"
    doc = SimpleDocTemplate(str(out_path), pagesize=landscape(A4), leftMargin=28, rightMargin=28, topMargin=28, bottomMargin=28)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ReportTitle", parent=styles["Heading1"], fontSize=16, textColor=colors.HexColor("#0F172A"), spaceAfter=4)
    sub_style = ParagraphStyle("ReportSub", parent=styles["Normal"], fontSize=8, textColor=colors.HexColor("#475569"), spaceAfter=10)
    elements = [Paragraph(f"ResolveIQ AI — {title}", title_style), Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')} | Complaints: {stats['total']} | Category filter: {category_filter or 'All'} | Department filter: {department_filter or 'All'}", sub_style)]
    kpi_data = [["Total Complaints", "Resolved / Closed", "Open / Active", "Resolution Rate", "Escalated", "SLA Breached"], [stats["total"], stats["resolved"], stats["active"], f"{stats['resolution_rate']}%", stats["escalated"], stats["sla_breached"]]]
    kt = Table(kpi_data, colWidths=[129]*6)
    kt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1E293B")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),8),("ALIGN",(0,0),(-1,-1),"CENTER"),("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#CBD5E1")),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    elements += [kt, Spacer(1, 12)]
    elements.append(Paragraph("Visual Analytics", styles["Heading2"]))
    chart_rows = [[_pdf_chart("Complaints by Status", list(stats["statuses"].keys()), list(stats["statuses"].values()), "pie"), _pdf_chart("Complaints by Category", list(stats["categories"].keys()), list(stats["categories"].values())), _pdf_chart("Complaints by Priority", list(stats["priorities"].keys()), list(stats["priorities"].values()))]]
    ct = Table(chart_rows, colWidths=[260,260,260])
    ct.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),("BOX",(0,0),(-1,-1),0.4,colors.HexColor("#CBD5E1")),("INNERGRID",(0,0),(-1,-1),0.4,colors.HexColor("#E2E8F0"))]))
    elements += [ct, Spacer(1, 8), _pdf_chart("Complaints by Department", list(stats["departments"].keys()), list(stats["departments"].values())), Spacer(1, 12)]
    elements.append(Paragraph(f"{title} — Detailed Data ({len(data_rows)} records)", styles["Heading2"]))
    pstyle = ParagraphStyle("cell", parent=styles["Normal"], fontSize=6, leading=7, wordWrap="CJK")
    table_data = [[Paragraph(str(h), pstyle) for h in headers]]
    for row in data_rows:
        table_data.append([Paragraph(str(v if v is not None else ""), pstyle) for v in row])
    if not data_rows:
        table_data.append([Paragraph("No matching records", pstyle)] + [""]*(len(headers)-1))
    available = 785
    widths = [available/len(headers)]*len(headers)
    tbl = Table(table_data, colWidths=widths, repeatRows=1, splitByRow=1)
    tbl.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1E293B")),("TEXTCOLOR",(0,0),(-1,0),colors.whitesmoke),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),6),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F8FAFC")]),("GRID",(0,0),(-1,-1),0.3,colors.HexColor("#CBD5E1")),("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),3),("RIGHTPADDING",(0,0),(-1,-1),3)]))
    elements.append(tbl)
    if report_type != "ticket_management":
        _pdf_complaint_register(tickets, elements, styles)
    doc.build(elements)
    return out_path


def _write_excel_table(ws, headers, rows, start_row=1):
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    border = Border(*( [Side(style="thin", color="CBD5E1")] * 4 ))
    for ci, h in enumerate(headers, 1):
        c = ws.cell(start_row, ci, h); c.fill=header_fill; c.font=header_font; c.alignment=Alignment(wrap_text=True, vertical="center"); c.border=border
    for ri, row in enumerate(rows, start_row+1):
        for ci, val in enumerate(row, 1):
            c=ws.cell(ri,ci,val); c.border=border; c.alignment=Alignment(vertical="top", wrap_text=True)
            if ri % 2 == 0: c.fill=PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    ws.freeze_panes = f"A{start_row+1}"; ws.auto_filter.ref = f"A{start_row}:{openpyxl.utils.get_column_letter(max(1,len(headers)))}{max(start_row,start_row+len(rows))}"
    for col in ws.columns:
        letter = openpyxl.utils.get_column_letter(col[0].column)
        max_len = min(max((len(str(c.value or "")) for c in col[:100]), default=12), 42)
        ws.column_dimensions[letter].width = max(14, max_len + 2)


def generate_excel_report(report_type: str, category_filter=None, department_filter=None) -> Path:
    headers, data_rows = query_report_rows(report_type, category_filter, department_filter)
    tickets = _filtered_ticket_rows(category_filter, department_filter)
    stats = _analytics(tickets)
    title = REPORT_TITLES.get(report_type, "ResolveIQ AI Operational Report")
    settings.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = settings.REPORTS_DIR / f"ResolveIQ_{report_type}.xlsx"
    wb = openpyxl.Workbook()
    overview = wb.active; overview.title = "Overview"
    overview["A1"] = f"ResolveIQ AI — {title}"; overview["A1"].font=Font(size=16,bold=True,color="0F172A")
    overview["A2"] = f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')} | Category: {category_filter or 'All'} | Department: {department_filter or 'All'}"
    kpis = [("Total Complaints",stats["total"]),("Resolved / Closed",stats["resolved"]),("Open / Active",stats["active"]),("Resolution Rate %",stats["resolution_rate"]),("Escalated",stats["escalated"]),("SLA Breached",stats["sla_breached"])]
    for i,(label,value) in enumerate(kpis):
        col=1+(i%3)*3; row=4+(i//3)*3
        overview.cell(row,col,label).font=Font(bold=True,color="FFFFFF"); overview.cell(row,col).fill=PatternFill("solid",fgColor="1E293B")
        overview.cell(row+1,col,value).font=Font(size=16,bold=True,color="0F766E"); overview.cell(row+1,col).number_format='0.0' if isinstance(value,float) else '0'
    # Chart source data lives on a dedicated worksheet and remains editable.
    data_ws=wb.create_sheet("Analytics Data")
    groups=[("Status",stats["statuses"]),("Category",stats["categories"]),("Priority",stats["priorities"]),("Department",stats["departments"]),("Month",stats["months"])]
    starts={}
    col=1
    for name,counter in groups:
        starts[name]=col
        data_ws.cell(1,col,name); data_ws.cell(1,col+1,"Complaints")
        for idx,(label,count) in enumerate(sorted(counter.items()),2):
            data_ws.cell(idx,col,label); data_ws.cell(idx,col+1,count)
        col+=3
    def add_bar(title, group, anchor, style="col"):
        start=starts[group]; end=max(2, 1+len(groups[[g[0] for g in groups].index(group)][1]))
        chart=BarChart(); chart.type=style; chart.style=10; chart.title=title; chart.y_axis.title="Complaints"; chart.x_axis.title=group
        chart.add_data(Reference(data_ws,min_col=start+1,min_row=1,max_row=end),titles_from_data=True)
        chart.set_categories(Reference(data_ws,min_col=start,min_row=2,max_row=end)); chart.height=7.2; chart.width=13.5
        overview.add_chart(chart,anchor)
    add_bar("Complaints by Status","Status","A11")
    add_bar("Complaints by Category","Category","J11")
    add_bar("Complaints by Priority","Priority","A26")
    add_bar("Complaints by Department","Department","J26")
    # Monthly trend as a line chart.
    start=starts["Month"]; end=max(2,1+len(stats["months"]))
    line=LineChart(); line.title="Complaints Raised — Monthly Trend"; line.y_axis.title="Complaints"; line.x_axis.title="Month"
    line.add_data(Reference(data_ws,min_col=start+1,min_row=1,max_row=end),titles_from_data=True)
    line.set_categories(Reference(data_ws,min_col=start,min_row=2,max_row=end)); line.height=7.2; line.width=13.5
    overview.add_chart(line,"A41")
    data_ws.sheet_state="hidden"
    report_ws=wb.create_sheet("Report Data")
    report_ws["A1"]=title; report_ws["A1"].font=Font(size=14,bold=True)
    _write_excel_table(report_ws,headers,data_rows,3)
    complaint_ws=wb.create_sheet("Complaint Register")
    complaint_ws["A1"]="Complete Complaint Register"; complaint_ws["A1"].font=Font(size=14,bold=True)
    complaint_ws["A2"]="Includes complaint description, requester, assignment, impact, priority, status, SLA, AI analysis, due dates and resolution notes."
    _write_excel_table(complaint_ws,COMPLAINT_HEADERS,[_complaint_values(r) for r in tickets],4)
    for ws in (overview, report_ws, complaint_ws):
        ws.sheet_view.showGridLines=False
    overview.column_dimensions["A"].width=24
    overview.column_dimensions["D"].width=20
    overview.column_dimensions["G"].width=20
    overview.column_dimensions["J"].width=22
    wb.save(str(out_path))
    return out_path
