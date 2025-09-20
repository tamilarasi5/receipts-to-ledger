from pymongo import MongoClient

MONGO_URL = "mongodb://receipts_user:receipts_pass@localhost:27017/?authSource=receipts_db"
DB_NAME = "receipts_db"

# Create client once
client = MongoClient(MONGO_URL)
db = client[DB_NAME]


def get_db():
    return db
