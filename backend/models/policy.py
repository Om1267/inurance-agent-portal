"""
Policy model and data access layer.
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from bson import ObjectId
from database import get_db
from utils.helpers import now_ist, serialize_doc, paginate_query
from utils.logger import get_logger

logger = get_logger("insurance.models.policy")

COMPANIES = ["ICICI", "NEW_INDIA", "TATA_AIG"]
POLICY_STATUSES = ["active", "expired", "cancelled", "pending"]


class PolicyModel:
    COLLECTION = "policies"

    @classmethod
    def _col(cls):
        return get_db()[cls.COLLECTION]

    # ── Create ────────────────────────────────────────────────────────────────

    @classmethod
    def create(cls, data: Dict[str, Any]) -> Dict:
        policy = {
            "policy_no": data["policy_no"],
            "company": data["company"],
            "sum_insured": data["sum_insured"],
            "remaining_sum_insured": data["sum_insured"],
            "premium": data["premium"],
            "start_date": data["start_date"],
            "end_date": data["end_date"],
            "proposer": data["proposer"],
            "insured_members": data.get("insured_members", []),
            "claims": [],
            "status": "active",
            "agent_id": data.get("agent_id"),
            "agent_name": data.get("agent_name", ""),
            "notes": data.get("notes", ""),
            "renewal_count": 0,
            "history": [],
            "created_at": now_ist(),
            "updated_at": now_ist(),
            "deleted_at": None,
        }
        result = cls._col().insert_one(policy)
        policy["_id"] = result.inserted_id
        logger.info(f"Policy created: {policy['policy_no']}")
        return serialize_doc(policy)

    # ── Read ──────────────────────────────────────────────────────────────────

    @classmethod
    def find_by_no(cls, policy_no: str) -> Optional[Dict]:
        doc = cls._col().find_one({"policy_no": policy_no, "deleted_at": None})
        return serialize_doc(doc) if doc else None

    @classmethod
    def find_by_no_raw(cls, policy_no: str) -> Optional[Dict]:
        return cls._col().find_one({"policy_no": policy_no, "deleted_at": None})

    @classmethod
    def find_by_id(cls, policy_id: str) -> Optional[Dict]:
        try:
            doc = cls._col().find_one({"_id": ObjectId(policy_id), "deleted_at": None})
            return serialize_doc(doc) if doc else None
        except Exception:
            return None

    @classmethod
    def search(cls, search: str = "", company: str = "", status: str = "",
               page: int = 1, limit: int = 20, agent_id: str = None) -> Dict:
        query: Dict = {"deleted_at": None}

        if agent_id:
            query["agent_id"] = agent_id

        if search:
            query["$or"] = [
                {"policy_no": {"$regex": search, "$options": "i"}},
                {"proposer.name": {"$regex": search, "$options": "i"}},
                {"proposer.contact.phone": {"$regex": search}},
                {"proposer.contact.email": {"$regex": search, "$options": "i"}},
            ]
        if company:
            query["company"] = company
        if status:
            query["status"] = status

        return paginate_query(cls._col(), query, page, limit, "created_at", -1)

    @classmethod
    def find_expiring_soon(cls, days: int = 30, agent_id: str = None) -> List[Dict]:
        """Find policies expiring within the next N days."""
        from datetime import timedelta
        now = now_ist()
        future = now + timedelta(days=days)
        query = {
            "end_date": {"$gte": now, "$lte": future},
            "status": "active",
            "deleted_at": None,
        }
        if agent_id:
            query["agent_id"] = agent_id
        
        cursor = cls._col().find(query)
        return [serialize_doc(d) for d in cursor]

    @classmethod
    def get_stats(cls, agent_id: str = None) -> Dict:
        """Return aggregate policy statistics."""
        db = get_db()
        now = now_ist()
        
        base_query = {"deleted_at": None}
        if agent_id:
            base_query["agent_id"] = agent_id
            
        total = cls._col().count_documents(base_query)
        
        active_query = {**base_query, "status": "active", "end_date": {"$gte": now}}
        active = cls._col().count_documents(active_query)
        
        expired_query = {**base_query, "end_date": {"$lt": now}}
        expired = cls._col().count_documents(expired_query)

        # Monthly revenue
        from datetime import timedelta
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        monthly_match = {"created_at": {"$gte": start_of_month}, "deleted_at": None}
        if agent_id:
            monthly_match["agent_id"] = agent_id
            
        monthly_pipeline = [
            {"$match": monthly_match},
            {"$group": {"_id": None, "revenue": {"$sum": "$premium"}, "count": {"$sum": 1}}},
        ]
        monthly_result = list(cls._col().aggregate(monthly_pipeline))
        monthly_revenue = monthly_result[0]["revenue"] if monthly_result else 0
        monthly_count = monthly_result[0]["count"] if monthly_result else 0

        # Total premium
        premium_match = {"deleted_at": None}
        if agent_id:
            premium_match["agent_id"] = agent_id
            
        premium_pipeline = [
            {"$match": premium_match},
            {"$group": {"_id": None, "total": {"$sum": "$premium"}}},
        ]
        premium_result = list(cls._col().aggregate(premium_pipeline))
        total_premium = premium_result[0]["total"] if premium_result else 0

        # Company breakdown
        company_pipeline = [
            {"$match": premium_match},
            {"$group": {"_id": "$company", "count": {"$sum": 1}, "premium": {"$sum": "$premium"}}},
        ]
        company_breakdown = list(cls._col().aggregate(company_pipeline))

        return {
            "total": total,
            "active": active,
            "expired": expired,
            "monthly_count": monthly_count,
            "monthly_revenue": monthly_revenue,
            "total_premium": total_premium,
            "company_breakdown": company_breakdown,
        }

    # ── Update ────────────────────────────────────────────────────────────────

    @classmethod
    def update(cls, policy_no: str, data: Dict) -> bool:
        data["updated_at"] = now_ist()
        result = cls._col().update_one(
            {"policy_no": policy_no},
            {"$set": data}
        )
        return result.modified_count > 0

    @classmethod
    def push_history(cls, policy_no: str, entry: Dict):
        cls._col().update_one(
            {"policy_no": policy_no},
            {"$push": {"history": entry}, "$set": {"updated_at": now_ist()}}
        )

    @classmethod
    def add_claim(cls, policy_no: str, claim: Dict, deduct_amount: int) -> bool:
        result = cls._col().update_one(
            {"policy_no": policy_no},
            {
                "$push": {"claims": claim},
                "$inc": {"remaining_sum_insured": -deduct_amount},
                "$set": {"updated_at": now_ist()},
            }
        )
        return result.modified_count > 0

    @classmethod
    def renew(cls, policy_no: str, start_date: datetime, end_date: datetime) -> bool:
        policy = cls.find_by_no_raw(policy_no)
        if not policy:
            return False
        entry = {
            "action": "renewed",
            "old_start": policy.get("start_date"),
            "old_end": policy.get("end_date"),
            "new_start": start_date,
            "new_end": end_date,
            "timestamp": now_ist(),
        }
        result = cls._col().update_one(
            {"policy_no": policy_no},
            {
                "$set": {
                    "start_date": start_date,
                    "end_date": end_date,
                    "remaining_sum_insured": policy["sum_insured"],
                    "claims": [],
                    "status": "active",
                    "updated_at": now_ist(),
                },
                "$inc": {"renewal_count": 1},
                "$push": {"history": entry},
            }
        )
        return result.modified_count > 0

    # ── Soft Delete ───────────────────────────────────────────────────────────

    @classmethod
    def soft_delete(cls, policy_no: str) -> bool:
        result = cls._col().update_one(
            {"policy_no": policy_no},
            {"$set": {"deleted_at": now_ist(), "status": "cancelled"}}
        )
        return result.modified_count > 0
