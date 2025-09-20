from datetime import datetime
from beanie import Document, Link
from pydantic import Field
from typing import Optional
from bson import ObjectId

# -----------------------------
# User model
# -----------------------------
class User(Document):
    id: Optional[int] = Field(alias="_id")
    email: str
    hashed_password: str
    role: str = "analyst"  # "admin" or "analyst"

    class Settings:
        name = "users"

    model_config = {
        "arbitrary_types_allowed": True
    }


# -----------------------------
# Tenant model
# -----------------------------
class Tenant(Document):
    id: Optional[int] = Field(alias="_id")
    name: str
    email: Optional[str] = None

    class Settings:
        name = "tenants"

    model_config = {
        "arbitrary_types_allowed": True
    }

# -----------------------------
# Invoice model
# -----------------------------
class Invoice(Document):
    id: Optional[ObjectId] = Field(default_factory=ObjectId, alias="_id")
    tenant: Link[Tenant]
    invoice_no: str
    amount_due: float
    currency: str
    issue_date: datetime

    class Settings:

        name = "invoices"

    model_config = {
        "arbitrary_types_allowed": True
    }


# -----------------------------
# BankTransaction model
# -----------------------------
class BankTransaction(Document):
    id: Optional[int] = Field(alias="_id")
    value_date: datetime
    description: str
    amount: float
    currency: str
    imported_batch_id: str
    external_id: Optional[str] = None

    class Settings:
        name = "bank_transactions"

    model_config = {
        "arbitrary_types_allowed": True
    }


# -----------------------------
# Match model
# -----------------------------
class Match(Document):
    id: Optional[int] = Field(alias="_id")
    bank_transaction: Link[BankTransaction]
    invoice: Link[Invoice]
    confidence_score: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
    accepted: bool = False  # optional to track acceptance

    class Settings:
        name = "matches"

    model_config = {
        "arbitrary_types_allowed": True
    }


