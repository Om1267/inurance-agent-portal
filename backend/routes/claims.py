"""
Claims routes — /api/v1/claims/*
Full workflow: submitted → under_review → investigation → approved/rejected → paid
"""
from flask import Blueprint, request, send_file
import io

from models.claim import ClaimModel
from models.policy import PolicyModel
from models.customer import AuditModel
from middleware.auth_middleware import auth_required, manager_or_admin_required, get_current_user
from validators.schemas import (
    CreateClaimSchema, UpdateClaimStatusSchema, AddClaimNoteSchema, validate_schema
)
from services.email_service import send_claim_status_email
from services.excel_service import export_claims_excel
from utils.helpers import (
    generate_claim_id, parse_date, success_response, error_response, now_ist
)
from utils.logger import get_logger

logger = get_logger("insurance.routes.claims")
claims_bp = Blueprint("claims", __name__, url_prefix="/api/v1/claims")


# ── List All Claims ───────────────────────────────────────────────────────────

@claims_bp.route("", methods=["GET"])
@auth_required
def list_claims():
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 20))
    search = request.args.get("search", "")
    status = request.args.get("status", "")
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    result = ClaimModel.search(search, status, page, limit, agent_id=agent_id)
    return success_response(result)


# ── Create Claim ──────────────────────────────────────────────────────────────

@claims_bp.route("", methods=["POST"])
@auth_required
def create_claim():
    body = request.get_json() or {}
    data, errors = validate_schema(CreateClaimSchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    policy_no = body.get("policy_no", "")
    policy = PolicyModel.find_by_no_raw(policy_no)
    if not policy:
        return error_response("Policy not found", 404)

    amount = data["amount"]
    remaining = policy.get("remaining_sum_insured", 0)

    if amount > remaining:
        return error_response(
            f"Claim amount ₹{amount:,} exceeds remaining sum insured ₹{remaining:,}",
            400
        )

    user = get_current_user()
    claim_id = generate_claim_id()

    claim = ClaimModel.create({
        "claim_id": claim_id,
        "policy_no": policy_no,
        "company": policy.get("company", ""),
        "claimee_name": data["claimee_name"],
        "claim_type": data["claim_type"],
        "amount": amount,
        "incident_date": parse_date(data["incident_date"]),
        "description": data.get("description", ""),
        "hospital_name": data.get("hospital_name", ""),
        "doctor_name": data.get("doctor_name", ""),
        "submitted_by": user.get("email", ""),
    })

    # Also embed claim in policy document (backward compatibility)
    PolicyModel.add_claim(policy_no, {
        "claim_id": claim_id,
        "claimee_name": data["claimee_name"],
        "claim_type": data["claim_type"],
        "amount": amount,
        "incident_date": parse_date(data["incident_date"]),
        "description": data.get("description", ""),
        "status": "submitted",
        "created_at": now_ist(),
    }, amount)

    AuditModel.log("create", "claim", claim_id, user.get("id"), user.get("email"),
                   {"policy_no": policy_no, "amount": amount})

    logger.info(f"Claim {claim_id} created for policy {policy_no}")
    return success_response(claim, "Claim submitted successfully", 201)


# ── Get Claim ─────────────────────────────────────────────────────────────────

@claims_bp.route("/<claim_id>", methods=["GET"])
@auth_required
def get_claim(claim_id: str):
    claim = ClaimModel.find_by_id(claim_id)
    if not claim:
        return error_response("Claim not found", 404)
    return success_response(claim)


# ── Get Claims by Policy ──────────────────────────────────────────────────────

@claims_bp.route("/policy/<policy_no>", methods=["GET"])
@auth_required
def get_claims_by_policy(policy_no: str):
    claims = ClaimModel.find_by_policy(policy_no)
    return success_response({"claims": claims, "count": len(claims)})


# ── Update Claim Status ───────────────────────────────────────────────────────

@claims_bp.route("/<claim_id>/status", methods=["PUT"])
@manager_or_admin_required
def update_claim_status(claim_id: str):
    body = request.get_json() or {}
    data, errors = validate_schema(UpdateClaimStatusSchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    claim = ClaimModel.find_by_id(claim_id)
    if not claim:
        return error_response("Claim not found", 404)

    user = get_current_user()
    new_status = data["status"]

    ClaimModel.update_status(
        claim_id=claim_id,
        new_status=new_status,
        note=data.get("note", ""),
        by=user.get("email", ""),
        approved_amount=data.get("approved_amount"),
        rejection_reason=data.get("rejection_reason", ""),
    )

    # If approved — update policy embedded claim status too
    if new_status in ("approved", "rejected", "paid"):
        policy = PolicyModel.find_by_no_raw(claim.get("policy_no", ""))
        if policy:
            claims_embedded = policy.get("claims", [])
            for c in claims_embedded:
                if c.get("claim_id") == claim_id:
                    c["status"] = new_status
                    break
            PolicyModel.update(claim.get("policy_no", ""), {"claims": claims_embedded})

        # Send email notification to proposer
        if policy:
            proposer = policy.get("proposer", {})
            send_claim_status_email(
                to=proposer.get("contact", {}).get("email", ""),
                name=proposer.get("name", ""),
                claim_id=claim_id,
                policy_no=claim.get("policy_no", ""),
                status=new_status,
                note=data.get("note", ""),
            )

    AuditModel.log("update_status", "claim", claim_id, user.get("id"), user.get("email"),
                   {"new_status": new_status})

    return success_response(message=f"Claim status updated to {new_status}")


# ── Add Note ──────────────────────────────────────────────────────────────────

@claims_bp.route("/<claim_id>/notes", methods=["POST"])
@auth_required
def add_note(claim_id: str):
    body = request.get_json() or {}
    data, errors = validate_schema(AddClaimNoteSchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    user = get_current_user()
    ClaimModel.add_note(claim_id, data["note"], user.get("email", ""))
    return success_response(message="Note added")


# ── Stats ─────────────────────────────────────────────────────────────────────

@claims_bp.route("/stats", methods=["GET"])
@auth_required
def get_claim_stats():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    stats = ClaimModel.get_stats(agent_id=agent_id)
    return success_response(stats)


# ── Excel Export ──────────────────────────────────────────────────────────────

@claims_bp.route("/export/excel", methods=["GET"])
@auth_required
def export_claims_to_excel():
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    result = ClaimModel.search(page=1, limit=10000, agent_id=agent_id)
    excel_bytes = export_claims_excel(result["items"])
    return send_file(
        io.BytesIO(excel_bytes),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="claims_export.xlsx",
    )
