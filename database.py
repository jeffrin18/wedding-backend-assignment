from pymongo import MongoClient

# CONNECT TO MONGODB
# If you have a cloud URL, replace 'mongodb://localhost:27017' with it.
client = MongoClient("mongodb://localhost:27017")

# 1. MASTER DATABASE
# This stores global info: which orgs exist and who their admins are.
master_db = client["wedding_company_master"]
org_collection = master_db["organizations"]
admin_collection = master_db["admins"]

# Helper to get a specific organization's database dynamically
def get_org_db(org_name):
    # This creates a collection name like 'org_Tesla'
    db_name = f"org_{org_name}" 
    return client[db_name]