"""
Quotes routes — /api/v1/quotes/*
Premium quote calculation from MongoDB quote collections.
"""
from flask import Blueprint, request
from database import get_db
from middleware.auth_middleware import auth_required
from utils.helpers import calculate_age, success_response, error_response
from utils.logger import get_logger

logger = get_logger("insurance.routes.quotes")
quotes_bp = Blueprint("quotes", __name__, url_prefix="/api/v1/quotes")

COMPANIES = ["ICICI", "NEW_INDIA", "TATA_AIG"]


def get_quote_collection(company: str):
    db = get_db()
    col_map = {
        "ICICI": db["icici_quotes"],
        "NEW_INDIA": db["new_india_quotes"],
        "TATA_AIG": db["tata_aig_quotes"],
    }
    return col_map.get(company)


@quotes_bp.route("", methods=["POST"])
@auth_required
def get_quotes():
    """
    Calculate premium quotes for all companies.
    Body: { si: int, dobs: [str] }
    """
    body = request.get_json() or {}
    si = body.get("si")
    dobs = body.get("dobs", [])

    if not si or not dobs:
        return error_response("si and dobs are required", 400)

    try:
        si = int(si)
    except ValueError:
        return error_response("si must be an integer", 400)

    ages = []
    for dob in dobs:
        try:
            ages.append(calculate_age(dob))
        except Exception:
            return error_response(f"Invalid DOB format: {dob}. Use YYYY-MM-DD", 400)

    results = {}
    for company in COMPANIES:
        col = get_quote_collection(company)
        company_total = 0
        member_premiums = []
        for age in ages:
            q = col.find_one({
                "min_age": {"$lte": age},
                "max_age": {"$gte": age},
                "si": si,
            }) if col is not None else None
            premium = q["premium"] if q else 0
            member_premiums.append({"age": age, "premium": premium})
            company_total += premium
        results[company] = {
            "total": company_total,
            "members": member_premiums,
        }

    return success_response({
        "si": si,
        "ages": ages,
        "quotes": results,
    })


@quotes_bp.route("/available-si", methods=["GET"])
@auth_required
def get_available_si():
    """Return available sum insured options."""
    db = get_db()
    si_list = db["icici_quotes"].distinct("si")
    si_list.sort()
    return success_response({"sum_insured_options": si_list})


@quotes_bp.route("/companies", methods=["GET"])
@auth_required
def get_supported_companies():
    """Return list of supported insurance companies."""
    return success_response({"companies": COMPANIES})

