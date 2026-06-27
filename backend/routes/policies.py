"""
Policy routes — /api/v1/policies/*
Full CRUD, search, pagination, renewal, PDF/Excel export.
"""
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import get_jwt_identity
import io

from models.policy import PolicyModel
from models.customer import AuditModel
from database import get_db
from middleware.auth_middleware import auth_required, role_required, get_current_user
from validators.schemas import CreatePolicySchema, RenewPolicySchema, validate_schema
from services.email_service import send_policy_issued_email, send_renewal_email
from services.pdf_service import generate_policy_pdf, generate_policies_report_pdf
from services.excel_service import export_policies_excel
from utils.helpers import (
    generate_policy_no, calculate_age, add_years, parse_date,
    success_response, error_response, created_response, now_ist, serialize_doc,
)
from utils.logger import get_logger

logger = get_logger("insurance.routes.policies")
policies_bp = Blueprint("policies", __name__, url_prefix="/api/v1/policies")


def _get_quote(company: str, age: int, si: int) -> int:
    """Look up premium for a given company, age and sum insured."""
    db = get_db()
    col_map = {
        "ICICI": db["icici_quotes"],
        "NEW_INDIA": db["new_india_quotes"],
        "TATA_AIG": db["tata_aig_quotes"],
    }
    col = col_map.get(company)
    if col is None:
        return 0
    q = col.find_one({"min_age": {"$lte": age}, "max_age": {"$gte": age}, "si": si})
    return q["premium"] if q else 0


# ── List Policies ─────────────────────────────────────────────────────────────

@policies_bp.route("", methods=["GET"])
@auth_required
def list_policies():
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 20))
    search = request.args.get("search", "")
    company = request.args.get("company", "")
    status = request.args.get("status", "")
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    result = PolicyModel.search(search, company, status, page, limit, agent_id=agent_id)
    return success_response(result)


# ── Create Policy ─────────────────────────────────────────────────────────────

@policies_bp.route("", methods=["POST"])
@auth_required
def create_policy():
    body = request.get_json() or {}
    data, errors = validate_schema(CreatePolicySchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    user = get_current_user()
    company = data["company"]
    si = data["sum_insured"]

    # Calculate proposer age
    proposer_age = calculate_age(data["proposer_dob"])

    # Build members list (proposer counts as member[0] for premium calc)
    all_dobs = [data["proposer_dob"]] + [m.get("dob", "") for m in data.get("members", [])]
    all_ages = [calculate_age(d) for d in all_dobs]

    # Calculate total premium
    premium = sum(_get_quote(company, age, si) for age in all_ages)

    # Build proposer object
    proposer = {
        "name": data["proposer_name"],
        "aadhaar": data["proposer_aadhaar"],
        "age": proposer_age,
        "dob": data["proposer_dob"],
        "contact": {
            "phone": data["proposer_phone"],
            "email": data["proposer_email"],
        },
    }

    # Build insured members
    insured_members = []
    raw_members = data.get("members", [])
    for i, m in enumerate(raw_members):
        age = calculate_age(m.get("dob", "")) if m.get("dob") else all_ages[i + 1]
        insured_members.append({
            "name": m.get("name", ""),
            "aadhaar": m.get("aadhaar", ""),
            "relation": m.get("relation", ""),
            "dob": m.get("dob", ""),
            "age": age,
        })

    start_date = parse_date(data["start_date"])
    end_date = add_years(start_date, 1)
    policy_no = generate_policy_no(company)

    policy = PolicyModel.create({
        "policy_no": policy_no,
        "company": company,
        "sum_insured": si,
        "premium": premium,
        "start_date": start_date,
        "end_date": end_date,
        "proposer": proposer,
        "insured_members": insured_members,
        "agent_id": user.get("id", ""),
        "agent_name": user.get("name", ""),
    })

    # Send email
    send_policy_issued_email(
        to=data["proposer_email"],
        proposer_name=data["proposer_name"],
        policy_no=policy_no,
        company=company,
        start_date=start_date.strftime("%d-%m-%Y"),
        end_date=end_date.strftime("%d-%m-%Y"),
        sum_insured=si,
        premium=premium,
    )

    AuditModel.log("create", "policy", policy_no, user.get("id"), user.get("email"),
                   {"policy_no": policy_no})

    logger.info(f"Policy created: {policy_no} by {user.get('email')}")
    return created_response(policy, f"Policy {policy_no} created successfully")


# ── Get Policy ────────────────────────────────────────────────────────────────

@policies_bp.route("/<policy_no>", methods=["GET"])
@auth_required
def get_policy(policy_no: str):
    policy = PolicyModel.find_by_no(policy_no)
    if not policy:
        return error_response("Policy not found", 404)
    return success_response(policy)


# ── Update Policy ─────────────────────────────────────────────────────────────

@policies_bp.route("/<policy_no>", methods=["PUT"])
@auth_required
def update_policy(policy_no: str):
    policy = PolicyModel.find_by_no(policy_no)
    if not policy:
        return error_response("Policy not found", 404)

    user = get_current_user()
    body = request.get_json() or {}
    allowed_fields = ["notes", "status"]
    update_data = {k: v for k, v in body.items() if k in allowed_fields}

    if not update_data:
        return error_response("No valid fields to update", 400)

    PolicyModel.update(policy_no, update_data)
    AuditModel.log("update", "policy", policy_no, user.get("id"), user.get("email"),
                   {"fields": list(update_data.keys())})
    return success_response(message="Policy updated")


# ── Upgrade Policy (Change Company / SI) ──────────────────────────────────────

@policies_bp.route("/<policy_no>/upgrade", methods=["PUT"])
@auth_required
def upgrade_policy(policy_no: str):
    """
    Change company and/or sum insured. Recalculates total premium,
    resets remaining sum insured, and clears claims history.
    """
    policy = PolicyModel.find_by_no_raw(policy_no)
    if not policy:
        return error_response("Policy not found", 404)

    body = request.get_json() or {}
    new_company = body.get("company", policy.get("company"))
    new_si = body.get("sum_insured", policy.get("sum_insured"))

    if not new_company and not new_si:
        return error_response("Nothing to update", 400)

    # Get ages of all insured people
    ages = []
    if policy.get("proposer") and policy["proposer"].get("age") is not None:
        ages.append(policy["proposer"]["age"])
    for m in policy.get("insured_members", []):
        if m.get("age") is not None:
            ages.append(m["age"])

    # Recalculate total premium
    total_premium = sum(_get_quote(new_company, age, int(new_si)) for age in ages)

    update_data = {
        "company": new_company,
        "sum_insured": int(new_si),
        "remaining_sum_insured": int(new_si),
        "premium": total_premium,
        "claims": []  # Reset claims
    }

    PolicyModel.update(policy_no, update_data)

    user = get_current_user()
    AuditModel.log("upgrade", "policy", policy_no, user.get("id"), user.get("email"), update_data)

    return success_response(
        {"new_premium": total_premium}, 
        message="Policy upgraded. Premium recalculated and claims reset."
    )



# ── Delete Policy (Soft) ──────────────────────────────────────────────────────

@policies_bp.route("/<policy_no>", methods=["DELETE"])
@role_required("admin", "manager")
def delete_policy(policy_no: str):
    if not PolicyModel.soft_delete(policy_no):
        return error_response("Policy not found", 404)
    user = get_current_user()
    AuditModel.log("delete", "policy", policy_no, user.get("id"), user.get("email"))
    return success_response(message="Policy deleted")


# ── Renew Policy ──────────────────────────────────────────────────────────────

@policies_bp.route("/<policy_no>/renew", methods=["POST"])
@auth_required
def renew_policy(policy_no: str):
    body = request.get_json() or {}
    data, errors = validate_schema(RenewPolicySchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    policy = PolicyModel.find_by_no(policy_no)
    if not policy:
        return error_response("Policy not found", 404)

    start_date = parse_date(data["start_date"])
    end_date = add_years(start_date, 1)

    PolicyModel.renew(policy_no, start_date, end_date)

    proposer = policy.get("proposer", {})
    send_renewal_email(
        to=proposer.get("contact", {}).get("email", ""),
        proposer_name=proposer.get("name", ""),
        policy_no=policy_no,
        company=policy.get("company", ""),
        start_date=start_date.strftime("%d-%m-%Y"),
        end_date=end_date.strftime("%d-%m-%Y"),
        sum_insured=policy.get("sum_insured", 0),
        premium=policy.get("premium", 0),
    )

    user = get_current_user()
    AuditModel.log("renew", "policy", policy_no, user.get("id"), user.get("email"))
    return success_response(message=f"Policy {policy_no} renewed successfully")


# ── Add Member ────────────────────────────────────────────────────────────────

@policies_bp.route("/<policy_no>/members", methods=["POST"])
@auth_required
def add_member(policy_no: str):
    policy = PolicyModel.find_by_no_raw(policy_no)
    if not policy:
        return error_response("Policy not found", 404)

    body = request.get_json() or {}
    dob = body.get("dob", "")
    age = calculate_age(dob) if dob else 0
    extra_premium = _get_quote(policy.get("company", ""), age, policy.get("sum_insured", 0))

    new_member = {
        "name": body.get("name", ""),
        "aadhaar": body.get("aadhaar", ""),
        "relation": body.get("relation", ""),
        "dob": dob,
        "age": age,
    }

    new_premium = policy.get("premium", 0) + extra_premium
    updated_members = list(policy.get("insured_members", [])) + [new_member]

    PolicyModel.update(policy_no, {
        "insured_members": updated_members,
        "premium": new_premium,
    })

    return success_response({
        "member": new_member,
        "extra_premium": extra_premium,
        "new_total_premium": new_premium,
    }, f"Member added (+₹{extra_premium:,})")


# ── Remove Member ─────────────────────────────────────────────────────────────

@policies_bp.route("/<policy_no>/members/<int:index>", methods=["DELETE"])
@auth_required
def remove_member(policy_no: str, index: int):
    policy = PolicyModel.find_by_no_raw(policy_no)
    if not policy:
        return error_response("Policy not found", 404)

    members = list(policy.get("insured_members", []))
    if index < 0 or index >= len(members):
        return error_response("Invalid member index", 400)

    removed = members[index]
    age = removed.get("age", 0)
    deduct_premium = _get_quote(policy.get("company", ""), age, policy.get("sum_insured", 0))
    members.pop(index)
    new_premium = max(0, policy.get("premium", 0) - deduct_premium)

    PolicyModel.update(policy_no, {"insured_members": members, "premium": new_premium})
    return success_response({"removed": removed, "new_total_premium": new_premium},
                             f"Member removed (-₹{deduct_premium:,})")


# ── PDF Export ────────────────────────────────────────────────────────────────

@policies_bp.route("/<policy_no>/export/pdf", methods=["GET"])
@auth_required
def export_policy_pdf(policy_no: str):
    policy = PolicyModel.find_by_no(policy_no)
    if not policy:
        return error_response("Policy not found", 404)
    pdf_bytes = generate_policy_pdf(policy)
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"policy_{policy_no}.pdf",
    )


@policies_bp.route("/export/pdf", methods=["GET"])
@auth_required
def export_all_policies_pdf():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    result = PolicyModel.search(page=1, limit=1000, agent_id=agent_id)
    pdf_bytes = generate_policies_report_pdf(result["items"], "Policies Report")
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="policies_report.pdf",
    )


# ── Excel Export ──────────────────────────────────────────────────────────────

@policies_bp.route("/export/excel", methods=["GET"])
@auth_required
def export_all_policies_excel():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    result = PolicyModel.search(
        search=request.args.get("search", ""),
        company=request.args.get("company", ""),
        page=1, limit=10000,
        agent_id=agent_id
    )
    excel_bytes = export_policies_excel(result["items"])
    return send_file(
        io.BytesIO(excel_bytes),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="policies_export.xlsx",
    )


# ── Stats ─────────────────────────────────────────────────────────────────────

@policies_bp.route("/stats", methods=["GET"])
@auth_required
def get_policy_stats():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    stats = PolicyModel.get_stats(agent_id=agent_id)
    return success_response(stats)


# ── Expiring Soon ─────────────────────────────────────────────────────────────

@policies_bp.route("/expiring", methods=["GET"])
@auth_required
def get_expiring_policies():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    days = int(request.args.get("days", 30))
    policies = PolicyModel.find_expiring_soon(days, agent_id=agent_id)
    return success_response({"policies": policies, "count": len(policies)})
