"""
Reports routes — /api/v1/reports/*
Revenue, company, agent, renewal, claims reports with PDF/Excel export.
"""
from flask import Blueprint, request, send_file
from datetime import timedelta
import io

from models.policy import PolicyModel
from models.claim import ClaimModel
from middleware.auth_middleware import auth_required, get_current_user
from services.excel_service import export_revenue_report_excel
from services.pdf_service import generate_policies_report_pdf
from services.email_service import send_renewal_reminder_email
from utils.helpers import success_response, error_response, now_ist
from utils.logger import get_logger
from database import get_db

logger = get_logger("insurance.routes.reports")
reports_bp = Blueprint("reports", __name__, url_prefix="/api/v1/reports")


@reports_bp.route("/dashboard", methods=["GET"])
@auth_required
def dashboard_stats():
    """Combined dashboard stats."""
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    
    policy_stats = PolicyModel.get_stats(agent_id)
    claim_stats = ClaimModel.get_stats(agent_id)
    expiring = PolicyModel.find_expiring_soon(30, agent_id)

    response_data = {
        "policies": policy_stats,
        "claims": claim_stats,
        "expiring_soon": len(expiring),
        "expiring_policies": expiring[:5],
    }

    if user.get("role") == "admin":
        from models.user import UserModel
        response_data["total_agents"] = UserModel._col().count_documents({"role": "agent", "deleted_at": None})

    return success_response(response_data)


@reports_bp.route("/revenue", methods=["GET"])
@auth_required
def revenue_report():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    
    policy_stats = PolicyModel.get_stats(agent_id)
    claim_stats = ClaimModel.get_stats(agent_id)

    return success_response({
        **policy_stats,
        "total_claims": claim_stats["total"],
        "pending_claims": claim_stats["pending"],
        "total_claim_amount": claim_stats["total_amount"],
        "approved_claim_amount": claim_stats["approved_amount"],
    })


@reports_bp.route("/renewals", methods=["GET"])
@auth_required
def renewal_report():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    
    days = int(request.args.get("days", 30))
    expiring = PolicyModel.find_expiring_soon(days, agent_id)
    return success_response({"policies": expiring, "count": len(expiring)})


@reports_bp.route("/claims", methods=["GET"])
@auth_required
def claims_report():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    
    stats = ClaimModel.get_stats(agent_id)
    result = ClaimModel.search(page=1, limit=100, agent_id=agent_id)
    return success_response({
        "stats": stats,
        "recent_claims": result["items"],
    })


@reports_bp.route("/company", methods=["GET"])
@auth_required
def company_report():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    
    db = get_db()
    match = {"deleted_at": None}
    if agent_id:
        match["agent_id"] = agent_id
        
    pipeline = [
        {"$match": match},
        {"$group": {
            "_id": "$company",
            "count": {"$sum": 1},
            "total_premium": {"$sum": "$premium"},
            "total_si": {"$sum": "$sum_insured"},
        }},
        {"$sort": {"count": -1}},
    ]
    results = list(db.policies.aggregate(pipeline))
    return success_response({"companies": results})


@reports_bp.route("/monthly", methods=["GET"])
@auth_required
def monthly_report():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    
    db = get_db()
    match = {"deleted_at": None}
    if agent_id:
        match["agent_id"] = agent_id
        
    pipeline = [
        {"$match": match},
        {"$group": {
            "_id": {
                "year": {"$year": "$created_at"},
                "month": {"$month": "$created_at"},
            },
            "count": {"$sum": 1},
            "revenue": {"$sum": "$premium"},
        }},
        {"$sort": {"_id.year": -1, "_id.month": -1}},
        {"$limit": 12},
    ]
    results = list(db.policies.aggregate(pipeline))
    return success_response({"monthly": results})


@reports_bp.route("/export/revenue/excel", methods=["GET"])
@auth_required
def export_revenue_excel():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    
    policy_stats = PolicyModel.get_stats(agent_id)
    claim_stats = ClaimModel.get_stats(agent_id)
    data = {
        **policy_stats,
        "total_claims": claim_stats["total"],
        "pending_claims": claim_stats["pending"],
        "total_claim_amount": claim_stats["total_amount"],
    }
    excel_bytes = export_revenue_report_excel(data)
    return send_file(
        io.BytesIO(excel_bytes),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="revenue_report.xlsx",
    )


@reports_bp.route("/send-renewal-reminder/<policy_no>", methods=["POST"])
@auth_required
def send_renewal_reminder(policy_no: str):
    from models.policy import PolicyModel
    policy = PolicyModel.find_by_no(policy_no)
    if not policy:
        return error_response("Policy not found", 404)

    proposer = policy.get("proposer", {})
    expiry = str(policy.get("end_date", ""))[:10]

    send_renewal_reminder_email(
        to=proposer.get("contact", {}).get("email", ""),
        proposer_name=proposer.get("name", ""),
        policy_no=policy_no,
        company=policy.get("company", ""),
        expiry_date=expiry,
        sum_insured=policy.get("sum_insured", 0),
        premium=policy.get("premium", 0),
    )
    return success_response(message=f"Renewal reminder sent for {policy_no}")
