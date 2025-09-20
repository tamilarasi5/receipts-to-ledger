from fastapi import APIRouter, Depends, HTTPException
from typing import Dict
from app.db import get_db

router = APIRouter()


@router.get("/preview/{imported_batch_id}")
def preview_journal(imported_batch_id: str, db=Depends(get_db)) -> Dict:
    """
    Preview journal entries for a given batch of matched bank transactions.
    Generates:
      - Debit entry for Cash (total amount)
      - Credit entries for Accounts Receivable per tenant
    """

    # Fetch all matches
    all_matches = list(db["matches"].find({}))
    if not all_matches:
        raise HTTPException(status_code=404, detail="No matches found in database")

    # Filter matches that belong to this batch using bank_txn.imported_batch_id
    matches = []
    for match in all_matches:
        bank_txn = db["bank_transactions"].find_one({
            "id": match["bank_txn_id"],
            "imported_batch_id": imported_batch_id
        })
        if bank_txn:
            match["bank_txn"] = bank_txn
            matches.append(match)

    if not matches:
        raise HTTPException(status_code=404, detail=f"No matches found for batch {imported_batch_id}")

    # Aggregate amounts per tenant
    tenant_sums = {}
    for match in matches:
        bank_txn = match["bank_txn"]

        invoice = db["invoices"].find_one({"id": match["invoice_id"]})
        if not invoice:
            continue

        tenant = db["tenants"].find_one({"id": invoice["tenant_id"]})
        if not tenant:
            continue

        tenant_name = tenant["name"]
        tenant_sums.setdefault(tenant_name, 0)
        tenant_sums[tenant_name] += bank_txn["amount"]

    if not tenant_sums:
        raise HTTPException(status_code=404, detail=f"No valid matches found for batch {imported_batch_id}")

    # Build journal entries
    total_cash = sum(tenant_sums.values())
    journal_entries = [{"account": "Cash", "debit": total_cash, "credit": 0}]
    for tenant_name, amount in tenant_sums.items():
        journal_entries.append({"account": f"AR - {tenant_name}", "debit": 0, "credit": amount})

    # Validate journal balance
    total_debit = sum(entry["debit"] for entry in journal_entries)
    total_credit = sum(entry["credit"] for entry in journal_entries)
    if total_debit != total_credit:
        raise HTTPException(status_code=500, detail="Journal entries are not balanced")

    return {"imported_batch_id": imported_batch_id, "journal_entries": journal_entries}
