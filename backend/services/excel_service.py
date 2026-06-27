"""
Excel export service using openpyxl.
"""
import io
from datetime import datetime
from typing import List, Dict, Any
import openpyxl
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter
from utils.logger import get_logger

logger = get_logger("insurance.services.excel")

BLUE = "1e3a8a"
LIGHT_BLUE = "eff6ff"
WHITE = "ffffff"
GRAY = "f8fafc"
ACCENT = "3b82f6"


def _header_style(ws, row: int, headers: List[str]):
    fill = PatternFill("solid", fgColor=BLUE)
    font = Font(bold=True, color=WHITE, size=10)
    align = Alignment(horizontal="center", vertical="center")
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.fill = fill
        cell.font = font
        cell.alignment = align


def _row_style(ws, row: int, values: List, alternate: bool = False):
    fill = PatternFill("solid", fgColor=LIGHT_BLUE if alternate else WHITE)
    font = Font(size=9)
    for col, val in enumerate(values, 1):
        cell = ws.cell(row=row, column=col, value=val)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(vertical="center")


def _auto_column_widths(ws):
    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=0)
        ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 40)


def _add_title(ws, title: str, subtitle: str, cols: int):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=cols)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=cols)
    t = ws.cell(row=1, column=1, value=title)
    t.font = Font(bold=True, size=14, color=BLUE)
    t.alignment = Alignment(horizontal="center")
    s = ws.cell(row=2, column=1, value=subtitle)
    s.font = Font(size=9, color="94a3b8")
    s.alignment = Alignment(horizontal="center")


def export_policies_excel(policies: List[Dict]) -> bytes:
    """Export policies list to Excel."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Policies"
    ws.sheet_view.showGridLines = False

    headers = ["Policy No.", "Company", "Proposer Name", "Phone", "Email",
               "Sum Insured", "Premium", "Start Date", "End Date", "Status", "Renewal Count"]
    _add_title(ws, "Enterprise Insurance Management System",
               f"Policies Export — {datetime.now().strftime('%d-%m-%Y %H:%M')}", len(headers))

    _header_style(ws, 4, headers)

    for i, p in enumerate(policies):
        proposer = p.get("proposer", {})
        contact = proposer.get("contact", {})
        row_data = [
            p.get("policy_no", ""),
            p.get("company", ""),
            proposer.get("name", ""),
            contact.get("phone", ""),
            contact.get("email", ""),
            p.get("sum_insured", 0),
            p.get("premium", 0),
            str(p.get("start_date", ""))[:10],
            str(p.get("end_date", ""))[:10],
            p.get("status", "").upper(),
            p.get("renewal_count", 0),
        ]
        _row_style(ws, i + 5, row_data, alternate=(i % 2 == 1))

    ws.row_dimensions[4].height = 24
    _auto_column_widths(ws)

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def export_claims_excel(claims: List[Dict]) -> bytes:
    """Export claims list to Excel."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Claims"
    ws.sheet_view.showGridLines = False

    headers = ["Claim ID", "Policy No.", "Company", "Claimee", "Type",
               "Amount", "Status", "Incident Date", "Submitted By", "Created At"]
    _add_title(ws, "Enterprise Insurance Management System",
               f"Claims Export — {datetime.now().strftime('%d-%m-%Y %H:%M')}", len(headers))
    _header_style(ws, 4, headers)

    for i, c in enumerate(claims):
        row_data = [
            c.get("claim_id", ""),
            c.get("policy_no", ""),
            c.get("company", ""),
            c.get("claimee_name", ""),
            c.get("claim_type", ""),
            c.get("amount", 0),
            c.get("status", "").upper(),
            str(c.get("incident_date", ""))[:10],
            c.get("submitted_by", ""),
            str(c.get("created_at", ""))[:16],
        ]
        _row_style(ws, i + 5, row_data, alternate=(i % 2 == 1))

    _auto_column_widths(ws)
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def export_revenue_report_excel(data: Dict) -> bytes:
    """Export revenue report to Excel."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Revenue Report"
    ws.sheet_view.showGridLines = False

    _add_title(ws, "Revenue Report",
               f"Enterprise Insurance — {datetime.now().strftime('%B %Y')}", 3)

    ws.cell(row=4, column=1, value="Metric").font = Font(bold=True, color=BLUE)
    ws.cell(row=4, column=2, value="Value").font = Font(bold=True, color=BLUE)

    metrics = [
        ("Total Policies", data.get("total", 0)),
        ("Active Policies", data.get("active", 0)),
        ("Expired Policies", data.get("expired", 0)),
        ("Total Premium Collected", f"₹{data.get('total_premium', 0):,}"),
        ("Monthly Revenue", f"₹{data.get('monthly_revenue', 0):,}"),
        ("This Month Policies", data.get("monthly_count", 0)),
        ("Total Claims", data.get("total_claims", 0)),
        ("Pending Claims", data.get("pending_claims", 0)),
        ("Total Claim Amount", f"₹{data.get('total_claim_amount', 0):,}"),
    ]

    for i, (metric, value) in enumerate(metrics):
        ws.cell(row=i + 5, column=1, value=metric)
        ws.cell(row=i + 5, column=2, value=value)
        if i % 2 == 1:
            for col in range(1, 3):
                ws.cell(row=i + 5, column=col).fill = PatternFill("solid", fgColor=LIGHT_BLUE)

    _auto_column_widths(ws)
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
