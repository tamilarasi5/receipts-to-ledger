# from datetime import date
# from sqlalchemy.orm import Session
# from sqlalchemy import text  # Import text from sqlalchemy
# from db import SessionLocal, engine, Base
# from models import Tenant, Invoice
#
# def seed_data():
#     # Create tables if they don't exist yet
#     Base.metadata.create_all(bind=engine)
#
#     db: Session = SessionLocal()
#
#     try:
#         # Clear existing data (optional but useful for re-seeding)
#         db.query(Invoice).delete()  # Deletes all existing invoices
#         db.query(Tenant).delete()  # Deletes all existing tenants
#         db.commit()
#
#         # Reset the auto-incremented primary key for tenants and invoices
#         db.execute(text('ALTER SEQUENCE tenants_id_seq RESTART WITH 1'))  # Reset tenant sequence
#         db.execute(text('ALTER SEQUENCE invoices_id_seq RESTART WITH 1'))  # Reset invoice sequence
#         db.commit()
#
#         # Create tenants
#         tenants = [
#             Tenant(name="ACME Corp", email="contact@acmecorp.com"),
#             Tenant(name="Megacorp", email="billing@megacorp.com"),
#             Tenant(name="John Doe Holdings", email="john@doe.com"),
#         ]
#
#         db.add_all(tenants)
#         db.flush()  # flush to assign IDs to tenants
#
#         # Create invoices with correct tenant_id references
#         invoices = [
#             Invoice(
#                 tenant_id=tenants[0].id,  # ACME Corp
#                 invoice_no="INV-1007",
#                 amount_due=1200.00,
#                 currency="USD",
#                 issue_date=date(2025, 1, 1),
#             ),
#             Invoice(
#                 tenant_id=tenants[2].id,  # John Doe Holdings
#                 invoice_no="INV-1002",
#                 amount_due=800.00,
#                 currency="USD",
#                 issue_date=date(2025, 1, 5),
#             ),
#             Invoice(
#                 tenant_id=tenants[1].id,  # Megacorp
#                 invoice_no="INV-1009",
#                 amount_due=950.00,
#                 currency="USD",
#                 issue_date=date(2025, 1, 7),
#             ),
#         ]
#
#         db.add_all(invoices)
#         db.commit()
#
#         print("Seed data inserted successfully!")
#
#     except Exception as e:
#         db.rollback()
#         print(f"Error seeding data: {e}")
#     finally:
#         db.close()
#
# if __name__ == "__main__":
#     seed_data()
from datetime import datetime
from pymongo import MongoClient

client = MongoClient(
    "mongodb://receipts_user:receipts_pass@localhost:27017/?authSource=receipts_db"
)
db = client["receipts_db"]

def seed_data():
    try:
        tenants = [
            {"id": 1, "name": "ACME Corp", "email": "contact@acmecorp.com"},
            {"id": 2, "name": "Megacorp", "email": "billing@megacorp.com"},
            {"id": 3, "name": "John Doe Holdings", "email": "john@doe.com"},
        ]

        for tenant in tenants:
            db["tenants"].replace_one({"id": tenant["id"]}, tenant, upsert=True)

        # Insert invoices linked to tenant IDs
        invoices = [
            {"id": 1, "tenant_id": 1, "invoice_no": "INV-1007", "amount_due": 1200, "currency": "USD", "issue_date": datetime(2025, 1, 1)},
            {"id": 2, "tenant_id": 2, "invoice_no": "INV-1009", "amount_due": 950, "currency": "USD", "issue_date": datetime(2025, 1, 7)},
            {"id": 3, "tenant_id": 3, "invoice_no": "INV-1002", "amount_due": 800, "currency": "USD", "issue_date": datetime(2025, 1, 5)},
        ]

        for invoice in invoices:
            db["invoices"].replace_one({"id": invoice["id"]}, invoice, upsert=True)

        print("Seed data inserted/updated successfully!")

    finally:
        client.close()

if __name__ == "__main__":
    seed_data()
