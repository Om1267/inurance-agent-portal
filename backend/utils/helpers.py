"""
Helper utilities for the Enterprise Insurance Management System.
"""
import random
import string
import re
from datetime import datetime, date
from typing import Any, Dict, Optional
from bson import ObjectId
import pytz


IST = pytz.timezone("Asia/Kolkata")


# ── ID Generators ────────────────────────────────────────────────────────────

def generate_policy_no(company: str) -> str:
    """Generate a unique policy number based on company prefix."""
    rnd = random.randint(100, 999)
    prefix_map = {
        "TATA_AIG": "21040",
        "NEW_INDIA": "19012",
        "ICICI": "13045",
    }
    prefix = prefix_map.get(company, "00000")
    suffix = "".join(random.choices(string.ascii_uppercase, k=3))
    return f"{prefix}{rnd}{suffix}"


def generate_claim_id() -> str:
    return f"CLM{random.randint(100000, 999999)}"


def generate_otp(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


def generate_customer_id() -> str:
    return f"CUST{random.randint(100000, 999999)}"


# ── Serialization ─────────────────────────────────────────────────────────────

def serialize_doc(doc: Any) -> Any:
    """Recursively convert MongoDB document to JSON-serializable dict."""
    if doc is None:
        return None
    if isinstance(doc, list):
        return [serialize_doc(item) for item in doc]
    if isinstance(doc, dict):
        result = {}
        for key, value in doc.items():
            if key == "_id":
                result["id"] = str(value)
            elif isinstance(value, ObjectId):
                result[key] = str(value)
            elif isinstance(value, datetime):
                result[key] = value.strftime("%Y-%m-%dT%H:%M:%S")
            elif isinstance(value, date):
                result[key] = value.strftime("%Y-%m-%d")
            elif isinstance(value, (dict, list)):
                result[key] = serialize_doc(value)
            else:
                result[key] = value
        return result
    if isinstance(doc, ObjectId):
        return str(doc)
    if isinstance(doc, datetime):
        return doc.strftime("%Y-%m-%dT%H:%M:%S")
    return doc


# ── Date Utilities ────────────────────────────────────────────────────────────

def now_ist() -> datetime:
    """Return current datetime in IST."""
    return datetime.now(IST)


def parse_date(date_str: str, fmt: str = "%Y-%m-%d") -> datetime:
    return datetime.strptime(date_str, fmt)


def add_years(dt: datetime, years: int = 1) -> datetime:
    try:
        return dt.replace(year=dt.year + years)
    except ValueError:
        return dt.replace(year=dt.year + years, day=28)


def calculate_age(dob_str: str) -> int:
    """Calculate age from DOB string (YYYY-MM-DD)."""
    dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


# ── Validation Helpers ────────────────────────────────────────────────────────

def is_valid_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def is_valid_phone(phone: str) -> bool:
    pattern = r"^\+?[1-9]\d{9,14}$"
    return bool(re.match(pattern, phone.replace(" ", "").replace("-", "")))


def is_valid_aadhaar(aadhaar: str) -> bool:
    return len(aadhaar) == 12 and aadhaar.isdigit()


def is_strong_password(password: str) -> bool:
    """Enforce: min 8 chars, 1 uppercase, 1 lowercase, 1 digit, 1 special char."""
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"\d", password):
        return False
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False
    return True


# ── Pagination ────────────────────────────────────────────────────────────────

def paginate_query(collection, query: Dict, page: int = 1, limit: int = 20,
                   sort_field: str = "_id", sort_dir: int = -1) -> Dict:
    """Execute a paginated MongoDB query and return structured result."""
    skip = (page - 1) * limit
    total = collection.count_documents(query)
    cursor = collection.find(query).sort(sort_field, sort_dir).skip(skip).limit(limit)
    items = [serialize_doc(doc) for doc in cursor]
    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit,
        "has_next": page * limit < total,
        "has_prev": page > 1,
    }


# ── Response Helpers ──────────────────────────────────────────────────────────

def success_response(data: Any = None, message: str = "Success", status: int = 200) -> tuple:
    return {"success": True, "message": message, "data": data}, status


def error_response(message: str = "Error", status: int = 400, errors: Any = None) -> tuple:
    resp = {"success": False, "message": message}
    if errors:
        resp["errors"] = errors
    return resp, status


def created_response(data: Any = None, message: str = "Created successfully") -> tuple:
    return success_response(data, message, 201)
