from pymongo import MongoClient
from .configureDB import settings


client = MongoClient(
    settings.MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

db = client[settings.DATABASE_NAME]


# All the table we made

invoices = db["invoices"]

company_dataset = db["company_dataset"]

contract_rules = db["contract_rules"]

validation_results = db["validation_results"]
