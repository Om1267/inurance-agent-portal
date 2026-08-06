"""
Customer model and data access layer.
"""
from typing import Optional, Dict, Any, List
from bson import ObjectId
from database import get_db
from utils.helpers import now_ist, serialize_doc, paginate_query, generate_customer_id
from utils.logger import get_logger

logger = get_logger("insurance.models.customer")


class CustomerModel:
    COLLECTION = "customers"

    @classmethod
    def _col(cls):
        return get_db()[cls.COLLECTION]

    @classmethod
    def create(cls, data: Dict[str, Any]) -> Dict:
        customer = {
            "customer_id": data.get("customer_id", generate_customer_id()),
            "name": data["name"],
            "email": data["email"].lower().strip(),
            "phone": data.get("phone", ""),
            "aadhaar": data.get("aadhaar", ""),
            "dob": data.get("dob", ""),
            "gender": data.get("gender", ""),
            "address": data.get("address", {}),
            "nominee": data.get("nominee", {}),
            "documents": data.get("documents", []),
            "medical_history": data.get("medical_history", []),
            "policies": data.get("policies", []),
            "agent_id": data.get("agent_id", ""),
            "agent_name": data.get("agent_name", ""),
            "communication_history": [],
            "created_at": now_ist(),
            "updated_at": now_ist(),
            "deleted_at": None,
        }
        result = cls._col().insert_one(customer)
        customer["_id"] = result.inserted_id
        logger.info(f"Customer created: {customer['customer_id']}")
        return serialize_doc(customer)

    @classmethod
    def find_by_id(cls, customer_id: str) -> Optional[Dict]:
        doc = cls._col().find_one({"customer_id": customer_id, "deleted_at": None})
        return serialize_doc(doc) if doc else None

    @classmethod
    def find_by_email(cls, email: str) -> Optional[Dict]:
        doc = cls._col().find_one({"email": email.lower(), "deleted_at": None})
        return serialize_doc(doc) if doc else None

    @classmethod
    def search(cls, search: str = "", page: int = 1, limit: int = 20, agent_id: str = None) -> Dict:
        query: Dict = {"deleted_at": None}
        if agent_id:
            query["agent_id"] = agent_id
            
        if search:
            query["$or"] = [
                {"name": {"$regex": search, "$options": "i"}},
                {"email": {"$regex": search, "$options": "i"}},
                {"phone": {"$regex": search}},
                {"customer_id": {"$regex": search, "$options": "i"}},
            ]
        return paginate_query(cls._col(), query, page, limit, "created_at", -1)

    @classmethod
    def update(cls, customer_id: str, data: Dict) -> bool:
        data["updated_at"] = now_ist()
        result = cls._col().update_one(
            {"customer_id": customer_id},
            {"$set": data}
        )
        return result.modified_count > 0

    @classmethod
    def soft_delete(cls, customer_id: str) -> bool:
        result = cls._col().update_one(
            {"customer_id": customer_id},
            {"$set": {"deleted_at": now_ist()}}
        )
        return result.modified_count > 0


class AuditModel:
    COLLECTION = "audit_logs"

    @classmethod
    def _col(cls):
        return get_db()[cls.COLLECTION]

    @classmethod
    def log(cls, action: str, resource: str, resource_id: str,
            user_id: str = "", user_email: str = "",
            details: Dict = None, ip: str = "") -> None:
        entry = {
            "action": action,
            "resource": resource,
            "resource_id": resource_id,
            "user_id": user_id,
            "user_email": user_email,
            "details": details or {},
            "ip": ip,
            "timestamp": now_ist(),
        }
        cls._col().insert_one(entry)

    @classmethod
    def find_recent(cls, limit: int = 50) -> List[Dict]:
        cursor = cls._col().find({}).sort("timestamp", -1).limit(limit)
        return [serialize_doc(d) for d in cursor]

    @classmethod
    def find_by_user(cls, user_id: str, limit: int = 50) -> List[Dict]:
        cursor = cls._col().find({"user_id": user_id}).sort("timestamp", -1).limit(limit)
        return [serialize_doc(d) for d in cursor]


class NotificationModel:
    COLLECTION = "notifications"

    @classmethod
    def _col(cls):
        return get_db()[cls.COLLECTION]

    @classmethod
    def create(cls, user_id: str, title: str, message: str,
               notif_type: str = "info", link: str = "") -> Dict:
        notif = {
            "user_id": user_id,
            "title": title,
            "message": message,
            "type": notif_type,
            "link": link,
            "is_read": False,
            "created_at": now_ist(),
        }
        result = cls._col().insert_one(notif)
        notif["_id"] = result.inserted_id
        return serialize_doc(notif)

    @classmethod
    def find_by_user(cls, user_id: str, unread_only: bool = False) -> List[Dict]:
        query = {"user_id": user_id}
        if unread_only:
            query["is_read"] = False
        cursor = cls._col().find(query).sort("created_at", -1).limit(50)
        return [serialize_doc(d) for d in cursor]

    @classmethod
    def mark_read(cls, notif_id: str) -> bool:
        try:
            result = cls._col().update_one(
                {"_id": ObjectId(notif_id)},
                {"$set": {"is_read": True}}
            )
            return result.modified_count > 0
        except Exception:
            return False

    @classmethod
    def mark_all_read(cls, user_id: str) -> int:
        result = cls._col().update_many(
            {"user_id": user_id, "is_read": False},
            {"$set": {"is_read": True}}
        )
        return result.modified_count

    @classmethod
    def unread_count(cls, user_id: str) -> int:
        return cls._col().count_documents({"user_id": user_id, "is_read": False})

    @classmethod
    def delete(cls, notif_id: str) -> bool:
        try:
            result = cls._col().delete_one({"_id": ObjectId(notif_id)})
            return result.deleted_count > 0
        except Exception:
            return False

