**Receipts-to-Ledger Backend (MongoDB)**

Mini App: Bank Statement Reconciliation ➔ Invoice Matching ➔ Journal Preview
Backend APIs for ingesting bank transactions, matching to tenants/invoices, 
and generating journal previews using MongoDB.

**Tech Stack**

Python 3.11+
FastAPI (REST API framework)
Motor / PyMongo (MongoDB async driver / client)
MongoDB (Database)
PyJWT (JWT Authentication)
Docker & docker-compose (Containerized setup)
pytest (Unit & API testing)


**Features**

**Authentication** 
JWT-based login


**Collections**

tenants: _id, name, email
invoices: _id, tenant_id, invoice_no, amount_due, currency, issue_date
bank_transactions: _id, value_date, description, amount, currency, imported_batch_id, external_id
matches: _id, bank_txn_id, invoice_id, confidence_score, created_at
journal_preview: derived per batch (aggregate of matches)

**CSV Ingest**
Upload CSV → parse → validate → store as bank_transactions
Prevent duplicates using external_id or batch idempotency key

**Matching**
Exact amount match + fuzzy text match
Endpoint to run/re-run matching
Accept/override matches by analysts

**Journal Preview**
Aggregate per tenant: credit AR, debit cash total
Validate debits == credits
Export as CSV

**Observability & Ops**
Structured logging with request ID
Rate limiting on auth & uploads
Health check /healthz for service + MongoDB connection

Backend runs on http://localhost:8000

MongoDB on localhost:27017


## Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/receipts-backend.git
cd receipts-backend
```

### 2. Create virtual environment & install dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run MongoDB using Docker
```bash
docker-compose up -d
```

### 4. Start FastAPI server
```bash
uvicorn app.main:app --reload
```

### 5. Setup Environment Variables
Create a `.env` file in the root directory with the following content:
```
MONGO_URI=mongodb://localhost:27017/receipts_db
DATABASE_NAME=receipts_db
```

### 6. API Documentation
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)


