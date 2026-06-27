"""
PDF generation service using ReportLab.
"""
import io
from datetime import datetime
from typing import Dict, Any, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from utils.logger import get_logger

logger = get_logger("insurance.services.pdf")

BRAND_BLUE = colors.HexColor("#1e3a8a")
BRAND_LIGHT = colors.HexColor("#eff6ff")
BRAND_ACCENT = colors.HexColor("#3b82f6")
TEXT_COLOR = colors.HexColor("#334155")
SUBTLE = colors.HexColor("#94a3b8")


def _get_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("Title2", fontName="Helvetica-Bold", fontSize=18,
                               textColor=BRAND_BLUE, spaceAfter=4))
    styles.add(ParagraphStyle("Subtitle", fontName="Helvetica", fontSize=10,
                               textColor=SUBTLE, spaceAfter=12))
    styles.add(ParagraphStyle("SectionHead", fontName="Helvetica-Bold", fontSize=11,
                               textColor=BRAND_BLUE, spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle("Body2", fontName="Helvetica", fontSize=9,
                               textColor=TEXT_COLOR, spaceAfter=4))
    styles.add(ParagraphStyle("Small", fontName="Helvetica", fontSize=8,
                               textColor=SUBTLE, spaceAfter=2))
    return styles


def generate_policy_pdf(policy: Dict[str, Any]) -> bytes:
    """Generate a PDF for a single policy."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                             leftMargin=20*mm, rightMargin=20*mm,
                             topMargin=20*mm, bottomMargin=20*mm)
    styles = _get_styles()
    story = []

    # Header
    story.append(Paragraph("Enterprise Insurance Management System", styles["Title2"]))
    story.append(Paragraph("Policy Certificate", styles["Subtitle"]))
    story.append(HRFlowable(width="100%", thickness=2, color=BRAND_BLUE))
    story.append(Spacer(1, 12))

    # Policy Info Table
    story.append(Paragraph("Policy Information", styles["SectionHead"]))
    info_data = [
        ["Policy Number", policy.get("policy_no", "")],
        ["Insurance Company", policy.get("company", "")],
        ["Sum Insured", f"₹ {policy.get('sum_insured', 0):,}"],
        ["Remaining SI", f"₹ {policy.get('remaining_sum_insured', 0):,}"],
        ["Premium", f"₹ {policy.get('premium', 0):,}"],
        ["Start Date", str(policy.get("start_date", ""))[:10]],
        ["End Date", str(policy.get("end_date", ""))[:10]],
        ["Status", policy.get("status", "active").upper()],
    ]
    info_table = Table(info_data, colWidths=[60*mm, 100*mm])
    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), BRAND_LIGHT),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (0, -1), BRAND_BLUE),
        ("TEXTCOLOR", (1, 0), (1, -1), TEXT_COLOR),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, BRAND_LIGHT]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 12))

    # Proposer
    proposer = policy.get("proposer", {})
    story.append(Paragraph("Proposer Details", styles["SectionHead"]))
    contact = proposer.get("contact", {})
    proposer_data = [
        ["Name", proposer.get("name", "")],
        ["Aadhaar", proposer.get("aadhaar", "")],
        ["Age", str(proposer.get("age", ""))],
        ["Phone", contact.get("phone", "")],
        ["Email", contact.get("email", "")],
    ]
    proposer_table = Table(proposer_data, colWidths=[60*mm, 100*mm])
    proposer_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), BRAND_LIGHT),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (0, -1), BRAND_BLUE),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, BRAND_LIGHT]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(proposer_table)

    # Members
    members = policy.get("insured_members", [])
    if members:
        story.append(Spacer(1, 8))
        story.append(Paragraph("Insured Members", styles["SectionHead"]))
        member_data = [["Name", "Relation", "Age", "Aadhaar"]]
        for m in members:
            member_data.append([
                m.get("name", ""), m.get("relation", ""),
                str(m.get("age", "")), m.get("aadhaar", ""),
            ])
        member_table = Table(member_data, colWidths=[50*mm, 40*mm, 20*mm, 50*mm])
        member_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND_BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BRAND_LIGHT]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(member_table)

    # Footer
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=SUBTLE))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%d-%m-%Y %H:%M')} | "
        f"Enterprise Insurance Management System",
        styles["Small"]
    ))

    doc.build(story)
    return buffer.getvalue()


def generate_policies_report_pdf(policies: List[Dict], title: str = "Policies Report") -> bytes:
    """Generate a PDF report for a list of policies."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                             leftMargin=15*mm, rightMargin=15*mm,
                             topMargin=20*mm, bottomMargin=15*mm)
    styles = _get_styles()
    story = []

    story.append(Paragraph("Enterprise Insurance Management System", styles["Title2"]))
    story.append(Paragraph(title, styles["Subtitle"]))
    story.append(HRFlowable(width="100%", thickness=2, color=BRAND_BLUE))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        f"Total Records: {len(policies)} | "
        f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
        styles["Small"]
    ))
    story.append(Spacer(1, 8))

    if policies:
        table_data = [["Policy No.", "Company", "Proposer", "Sum Insured", "Premium", "Expiry", "Status"]]
        for p in policies:
            table_data.append([
                p.get("policy_no", ""),
                p.get("company", ""),
                p.get("proposer", {}).get("name", ""),
                f"₹{p.get('sum_insured', 0):,}",
                f"₹{p.get('premium', 0):,}",
                str(p.get("end_date", ""))[:10],
                p.get("status", "").upper(),
            ])

        col_widths = [35*mm, 25*mm, 35*mm, 25*mm, 22*mm, 22*mm, 18*mm]
        t = Table(table_data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND_BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BRAND_LIGHT]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#e2e8f0")),
            ("PADDING", (0, 0), (-1, -1), 4),
            ("ALIGN", (3, 0), (-1, -1), "RIGHT"),
        ]))
        story.append(t)

    doc.build(story)
    return buffer.getvalue()
