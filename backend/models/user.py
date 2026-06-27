"""
User model and data access layer.
Roles: admin, manager, agent, customer
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
import bcrypt
from bson import ObjectId
from database import get_db
from utils.helpers import now_ist, serialize_doc
from utils.logger import get_logger

logger = get_logger("insurance.models.user")


class UserModel:
    COLLECTION = "users"
    ROLES = ["admin", "manager", "agent", "customer"]

    @classmethod
    def _col(cls):
        return get_db()[cls.COLLECTION]

    # ── Create ────────────────────────────────────────────────────────────────

    @classmethod
    def create(cls, data: Dict[str, Any]) -> Dict:
        """Create a new user with hashed password."""
        plain_password = data.get("password", "")
        hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

        user = {
            "name": data["name"],
            "email": data["email"].lower().strip(),
            "password": hashed,
            "role": data.get("role", "agent"),
            "phone": data.get("phone", ""),
            "is_active": True,
            "is_email_verified": False,
            "profile_image": data.get("profile_image", ""),
            "permissions": cls._default_permissions(data.get("role", "agent")),
            "last_login": None,
            "login_count": 0,
            "created_at": now_ist(),
            "updated_at": now_ist(),
            "deleted_at": None,
        }

        result = cls._col().insert_one(user)
        user["_id"] = result.inserted_id
        logger.info(f"User created: {user['email']} (role: {user['role']})")
        return serialize_doc(user)

    # ── Read ──────────────────────────────────────────────────────────────────

    @classmethod
    def find_by_email(cls, email: str) -> Optional[Dict]:
        doc = cls._col().find_one({"email": email.lower().strip(), "deleted_at": None})
        return serialize_doc(doc) if doc else None

    @classmethod
    def find_by_id(cls, user_id: str) -> Optional[Dict]:
        try:
            doc = cls._col().find_one({"_id": ObjectId(user_id), "deleted_at": None})
            return serialize_doc(doc) if doc else None
        except Exception:
            return None

    @classmethod
    def find_by_id_raw(cls, user_id: str) -> Optional[Dict]:
        """Return raw doc with password (for auth purposes)."""
        try:
            return cls._col().find_one({"_id": ObjectId(user_id), "deleted_at": None})
        except Exception:
            return None

    @classmethod
    def find_by_email_raw(cls, email: str) -> Optional[Dict]:
        """Return raw doc with password hash."""
        return cls._col().find_one({"email": email.lower().strip(), "deleted_at": None})

    @classmethod
    def find_all(cls, query: Dict = None, page: int = 1, limit: int = 20) -> Dict:
        from utils.helpers import paginate_query
        q = query or {}
        q["deleted_at"] = None
        return paginate_query(cls._col(), q, page, limit, "created_at", -1)

    # ── Update ────────────────────────────────────────────────────────────────

    @classmethod
    def update(cls, user_id: str, data: Dict) -> bool:
        data["updated_at"] = now_ist()
        result = cls._col().update_one(
            {"_id": ObjectId(user_id)},
            {"$set": data}
        )
        return result.modified_count > 0

    @classmethod
    def update_password(cls, user_id: str, new_password: str) -> bool:
        hashed = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        result = cls._col().update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"password": hashed, "updated_at": now_ist()}}
        )
        return result.modified_count > 0

    @classmethod
    def update_last_login(cls, user_id: str):
        cls._col().update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"last_login": now_ist()}, "$inc": {"login_count": 1}}
        )

    @classmethod
    def verify_email(cls, user_id: str) -> bool:
        result = cls._col().update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"is_email_verified": True, "updated_at": now_ist()}}
        )
        return result.modified_count > 0

    # ── Soft Delete ───────────────────────────────────────────────────────────

    @classmethod
    def soft_delete(cls, user_id: str) -> bool:
        result = cls._col().update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"deleted_at": now_ist(), "is_active": False}}
        )
        return result.modified_count > 0

    # ── Auth Helpers ──────────────────────────────────────────────────────────

    @classmethod
    def verify_password(cls, plain: str, hashed: str) -> bool:
        try:
            return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
        except Exception:
            return False

    # ── Permissions ───────────────────────────────────────────────────────────

    @classmethod
    def _default_permissions(cls, role: str) -> List[str]:
        permissions = {
            "admin": [
                "users:read", "users:write", "users:delete",
                "policies:read", "policies:write", "policies:delete",
                "claims:read", "claims:write", "claims:delete", "claims:approve",
                "customers:read", "customers:write", "customers:delete",
                "reports:read", "reports:export",
                "settings:read", "settings:write",
                "notifications:send",
            ],
            "manager": [
                "users:read",
                "policies:read", "policies:write",
                "claims:read", "claims:write", "claims:approve",
                "customers:read", "customers:write",
                "reports:read", "reports:export",
                "notifications:send",
            ],
            "agent": [
                "policies:read", "policies:write",
                "claims:read", "claims:write",
                "customers:read", "customers:write",
                "reports:read",
            ],
            "customer": [
                "policies:read",
                "claims:read", "claims:write",
            ],
        }
        return permissions.get(role, [])

    @classmethod
    def has_permission(cls, user: Dict, permission: str) -> bool:
        return permission in user.get("permissions", [])
