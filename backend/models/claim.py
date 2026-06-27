"""
Claim model (standalone claims collection + embedded in policies).
Workflow: submitted → under_review → investigation → approved / rejected → paid
"""
from typing import Optional, Dict, Any, List
from bson import ObjectId
from database import get_db
from utils.helpers import now_ist, serialize_doc, paginate_query, generate_claim_id
from utils.logger import get_logger

logger = get_logger("insurance.models.claim")

CLAIM_STATUSES = ["submitted", "under_review", "investigation", "approved", "rejected", "paid"]
CLAIM_TYPES = ["hospitalization", "accident", "critical_illness", "maternity", "outpatient", "other"]


class ClaimModel:
    COLLECTION = "claims"

    @classmethod
    def _col(cls):
        return get_db()[cls.COLLECTION]

    # ── Create ────────────────────────────────────────────────────────────────

    @classmethod
    def create(cls, data: Dict[str, Any]) -> Dict:
        policy = get_db()["policies"].find_one({"policy_no": data["policy_no"], "deleted_at": None})
        agent_id = policy.get("agent_id", "") if policy else ""
        
        claim = {
            "claim_id": data.get("claim_id", generate_claim_id()),
            "policy_no": data["policy_no"],
            "company": data["company"],
            "claimee_name": data["claimee_name"],
            "claim_type": data.get("claim_type", "hospitalization"),
            "amount": data["amount"],
            "incident_date": data["incident_date"],
            "description": data.get("description", ""),
            "hospital_name": data.get("hospital_name", ""),
            "doctor_name": data.get("doctor_name", ""),
            "status": "submitted",
            "agent_id": agent_id,
            "attachments": data.get("attachments", []),
            "notes": [],
            "timeline": [
                {
                    "status": "submitted",
                    "timestamp": now_ist(),
                    "note": "Claim submitted",
                    "by": data.get("submitted_by", ""),
                }
            ],
            "submitted_by": data.get("submitted_by", ""),
            "reviewed_by": None,
            "approved_amount": None,
            "rejection_reason": None,
            "created_at": now_ist(),
            "updated_at": now_ist(),
            "deleted_at": None,
        }
        result = cls._col().insert_one(claim)
        claim["_id"] = result.inserted_id
        logger.info(f"Claim created: {claim['claim_id']} for policy {claim['policy_no']}")
        return serialize_doc(claim)

    # ── Read ──────────────────────────────────────────────────────────────────

    @classmethod
    def find_by_id(cls, claim_id: str) -> Optional[Dict]:
        doc = cls._col().find_one({"claim_id": claim_id, "deleted_at": None})
        return serialize_doc(doc) if doc else None

    @classmethod
    def find_by_policy(cls, policy_no: str) -> List[Dict]:
        cursor = cls._col().find({"policy_no": policy_no, "deleted_at": None}).sort("created_at", -1)
        return [serialize_doc(d) for d in cursor]

    @classmethod
    def search(cls, search: str = "", status: str = "", page: int = 1, limit: int = 20, agent_id: str = None) -> Dict:
        query: Dict = {"deleted_at": None}
        if agent_id:
            query["agent_id"] = agent_id
            
        if search:
            query["$or"] = [
                {"claim_id": {"$regex": search, "$options": "i"}},
                {"policy_no": {"$regex": search, "$options": "i"}},
                {"claimee_name": {"$regex": search, "$options": "i"}},
            ]
        if status:
            query["status"] = status
        return paginate_query(cls._col(), query, page, limit, "created_at", -1)

    @classmethod
    def get_stats(cls, agent_id: str = None) -> Dict:
        base_query = {"deleted_at": None}
        if agent_id:
            base_query["agent_id"] = agent_id
            
        total = cls._col().count_documents(base_query)
        pending = cls._col().count_documents({**base_query, "status": {"$in": ["submitted", "under_review", "investigation"]}})
        approved = cls._col().count_documents({**base_query, "status": "approved"})
        rejected = cls._col().count_documents({**base_query, "status": "rejected"})
        paid = cls._col().count_documents({**base_query, "status": "paid"})

        amount_pipeline = [
            {"$match": base_query},
            {"$group": {"_id": None, "total_amount": {"$sum": "$amount"}, "approved_amount": {"$sum": "$approved_amount"}}},
        ]
        result = list(cls._col().aggregate(amount_pipeline))
        amounts = result[0] if result else {}

        return {
            "total": total,
            "pending": pending,
            "approved": approved,
            "rejected": rejected,
            "paid": paid,
            "total_amount": amounts.get("total_amount", 0),
            "approved_amount": amounts.get("approved_amount", 0),
        }

    # ── Update ────────────────────────────────────────────────────────────────

    @classmethod
    def update_status(cls, claim_id: str, new_status: str, note: str = "",
                      by: str = "", approved_amount: int = None,
                      rejection_reason: str = None) -> bool:
        update: Dict = {
            "status": new_status,
            "updated_at": now_ist(),
        }
        timeline_entry = {
            "status": new_status,
            "timestamp": now_ist(),
            "note": note,
            "by": by,
        }
        if approved_amount is not None:
            update["approved_amount"] = approved_amount
        if rejection_reason:
            update["rejection_reason"] = rejection_reason
        if by:
            update["reviewed_by"] = by

        result = cls._col().update_one(
            {"claim_id": claim_id},
            {"$set": update, "$push": {"timeline": timeline_entry}}
        )
        return result.modified_count > 0

    @classmethod
    def add_note(cls, claim_id: str, note: str, by: str) -> bool:
        entry = {"note": note, "by": by, "timestamp": now_ist()}
        result = cls._col().update_one(
            {"claim_id": claim_id},
            {"$push": {"notes": entry}, "$set": {"updated_at": now_ist()}}
        )
        return result.modified_count > 0

    # ── Soft Delete ───────────────────────────────────────────────────────────

    @classmethod
    def soft_delete(cls, claim_id: str) -> bool:
        result = cls._col().update_one(
            {"claim_id": claim_id},
            {"$set": {"deleted_at": now_ist()}}
        )
        return result.modified_count > 0
