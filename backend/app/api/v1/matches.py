from fastapi import APIRouter, Depends, HTTPException
from typing import Dict
from app.db import get_db
from fuzzywuzzy import fuzz

router = APIRouter()

@router.post("/run/{batch_id}")
def run_matching(batch_id: str, db=Depends(get_db)) -> Dict:
    """
    Run the matching process for a given batch of bank transactions in MongoDB.
    Matches bank transactions to invoices based on:
    1. Exact amount + currency match
    2. Fuzzy text match of description to invoice_no or tenant name
    Uses `id` instead of `_id` for business logic.
    """
    # Fetch bank transactions for this batch
    bank_txns = list(db["bank_transactions"].find({"imported_batch_id": batch_id}))
    if not bank_txns:
        raise HTTPException(status_code=404, detail=f"No bank transactions found for batch {batch_id}")

    # Fetch all invoices and tenants
    invoices = list(db["invoices"].find())
    tenants = {t["id"]: t for t in db["tenants"].find()}  # lookup by tenant_id
    if not invoices:
        raise HTTPException(status_code=404, detail="No invoices found")

    matches = []
    skipped_matches = []

    for txn in bank_txns:
        for inv in invoices:
            confidence_score = 0.0

            # Rule 1: Exact amount + currency
            if txn["amount"] == inv["amount_due"] and txn["currency"] == inv["currency"]:
                confidence_score = 1.0
                print(f"Exact match: txn {txn['id']} <-> invoice {inv['id']}")

            # Rule 2: Fuzzy match if not exact
            if txn["amount"] != inv["amount_due"] or txn["currency"] != inv["currency"]:
                tenant_name = tenants.get(inv["tenant_id"], {}).get("name", "")

                fuzzy_score_description = fuzz.partial_ratio(txn["description"], inv["invoice_no"]) / 100.0
                fuzzy_score_tenant_name = fuzz.partial_ratio(txn["description"], tenant_name) / 100.0

                fuzzy_score = max(fuzzy_score_description, fuzzy_score_tenant_name)
                confidence_score = fuzzy_score * 0.3

            # Skip low-confidence
            if confidence_score < 0.5:
                print(f"Skipping txn {txn['id']} <-> invoice {inv['id']} (score {confidence_score})")
                continue

            # Check for existing match
            existing_match = db["matches"].find_one({
                "bank_txn_id": txn["id"],
                "invoice_id": inv["id"]
            })
            if existing_match:
                skipped_matches.append({
                    "bank_transaction_id": txn["id"],
                    "invoice_id": inv["id"],
                    "reason": "Match already exists"
                })
                continue

            # Insert new match
            last_match = db["matches"].find_one(sort=[("id", -1)])
            next_match_id = 1 if not last_match else last_match["id"] + 1

            new_match = {
                "id": next_match_id,  # business id
                "bank_txn_id": txn["id"],
                "invoice_id": inv["id"],
                "confidence_score": confidence_score,
            }
            db["matches"].insert_one(new_match)

            matches.append({
                "bank_transaction_id": txn["id"],
                "invoice_id": inv["id"],
                "amount": txn["amount"],
                "confidence_score": confidence_score,
            })

    if not matches and not skipped_matches:
        return {"batch_id": batch_id, "matches": [], "detail": "No matches found"}

    matches_sorted = sorted(matches, key=lambda x: x["confidence_score"], reverse=True)

    return {
        "batch_id": batch_id,
        "matches": matches_sorted,
        "skipped_matches": skipped_matches
    }

# -------------------------------
# Method 2: Get Proposed Matches
# -------------------------------
# -------------------------------
# Method 2: Get Proposed Matches
# -------------------------------
@router.get("/matches/{batch_id}")
def get_proposed_matches(batch_id: str, db=Depends(get_db)) -> Dict:
    """
    Retrieve all proposed matches for a batch, sorted by confidence score.
    Uses custom integer `id` instead of MongoDB `_id`.
    """
    bank_txn_ids = [txn["id"] for txn in db["bank_transactions"].find({"imported_batch_id": batch_id})]

    matches = list(db["matches"].find({"bank_txn_id": {"$in": bank_txn_ids}}))

    if not matches:
        raise HTTPException(status_code=404, detail=f"No matches found for batch {batch_id}")

    matches_sorted = sorted(matches, key=lambda m: m["confidence_score"], reverse=True)

    return {
        "batch_id": batch_id,
        "matches": [
            {
                "match_id": m["id"],  # business ID
                "bank_txn_id": m["bank_txn_id"],
                "invoice_id": m["invoice_id"],
                "confidence_score": m["confidence_score"],
                "accepted": m.get("accepted", False)
            }
            for m in matches_sorted
        ]
    }


# -------------------------------
# Method 3: Accept Match
# -------------------------------
@router.put("/accept/{match_id}")
def accept_match(match_id: int, db=Depends(get_db)) -> Dict:
    """
    Allow the analyst to accept a match and update the match document.
    Uses custom integer `id`.
    """
    result = db["matches"].update_one(
        {"id": match_id},   # use custom id
        {"$set": {"accepted": True}}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail=f"Match with ID {match_id} not found")

    return {"detail": f"Match with ID {match_id} accepted successfully"}


# -------------------------------
# Method 4: Reject Match
# -------------------------------
@router.put("/reject/{match_id}")
def reject_match(match_id: int, db=Depends(get_db)) -> Dict:
    """
    Allow the analyst to reject a match and delete it from the collection.
    Uses custom integer `id`.
    """
    result = db["matches"].delete_one({"id": match_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail=f"Match with ID {match_id} not found")

    return {"detail": f"Match with ID {match_id} rejected and deleted successfully"}