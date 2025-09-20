from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
import csv
from io import StringIO
from datetime import datetime
import uuid
from app.db import get_db  # Returns MongoDB db instance

router = APIRouter()
@router.post("/csv")
async def upload_csv(file: UploadFile = File(...), db=Depends(get_db)):
    """
    Upload CSV of bank transactions and insert into MongoDB.
    Skips duplicates based on `external_id`.
    """
    content = await file.read()
    decoded_content = content.decode("utf-8")
    csv_reader = csv.DictReader(StringIO(decoded_content))

    processed_count = 0
    skipped_count = 0
    total_records = 0

    for row in csv_reader:
        total_records += 1
        external_id = row.get("external_id")
        amount = float(row["amount"])

        # Check for duplicate transaction
        existing_txn = db["bank_transactions"].find_one({"external_id": external_id})
        if existing_txn:
            skipped_count += 1
            continue  # Skip duplicate

        # Find last record for auto-increment
        last_txn = db["bank_transactions"].find_one(sort=[("id", -1)])
        next_id = 1 if not last_txn else last_txn["id"] + 1

        bank_txn = {
            "_id": str(uuid.uuid4()),  # MongoDB primary key (unique string UUID)
            "id": next_id,  # Custom integer ID
            "value_date": datetime.strptime(row["value_date"], "%Y-%m-%d"),
            "description": row["description"],
            "amount": amount,
            "currency": row["currency"],
            "imported_batch_id": str(uuid.uuid4()),
            "external_id": external_id,
        }

        db["bank_transactions"].insert_one(bank_txn)
        processed_count += 1

    # Return summary
    if processed_count == 0:
        return {
            "filename": file.filename,
            "detail": f"All {total_records} records are duplicates and were skipped.",
        }

    if skipped_count == total_records:
        return {
            "filename": file.filename,
            "detail": f"All {total_records} records were skipped as duplicates.",
        }

    return {
        "filename": file.filename,
        "detail": f"{processed_count} records processed, {skipped_count} duplicates skipped.",
    }