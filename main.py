from datetime import datetime, timedelta
from typing import Optional
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from jose import jwt, JWTError
from database import org_collection, admin_collection, get_org_db, client
from models import OrgCreate

# --- CONFIGURATION ---
SECRET_KEY = "supersecretkey"  # Keep this safe!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI()

# --- SECURITY TOOLS ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# This tells Swagger to use the /admin/login endpoint for the Green Button
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="admin/login")

# --- HELPER FUNCTIONS ---

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        org_name: str = payload.get("org")
        if email is None or org_name is None:
            raise credentials_exception
        return {"email": email, "org": org_name}
    except JWTError:
        raise credentials_exception

# --- APIs ---

@app.get("/")
def home():
    return {"message": "Wedding Company Backend is Running"}

@app.post("/org/create")
def create_organization(org: OrgCreate):
    # 1. Check if Org already exists
    if org_collection.find_one({"name": org.organization_name}):
        raise HTTPException(status_code=400, detail="Organization already exists")

    # 2. Hash the password
    hashed_password = pwd_context.hash(org.password)

    # 3. Save to Master Database
    new_org = {
        "name": org.organization_name,
        "collection_name": f"org_{org.organization_name}",
        "admin_email": org.email
    }
    org_collection.insert_one(new_org)

    # 4. Create Admin User
    new_admin = {
        "email": org.email,
        "password": hashed_password,
        "organization": org.organization_name
    }
    admin_collection.insert_one(new_admin)

    # 5. Create Dynamic Collection
    org_specific_db = get_org_db(org.organization_name)
    org_specific_db["metadata"].insert_one({"info": "Organization Created"})

    return {"message": "Organization created successfully", "org_name": org.organization_name}

# UPDATED: Now accepts form_data instead of JSON to make the Green Button work
@app.post("/admin/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Note: OAuth2 always calls the user field 'username', but we treat it as 'email'
    user = admin_collection.find_one({"email": form_data.username})
    
    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(
        data={"sub": user["email"], "org": user["organization"]}
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.delete("/org/delete")
def delete_organization(organization_name: str, current_user: dict = Depends(get_current_user)):
    # SECURITY CHECK: ensure the admin is deleting their OWN organization
    if current_user["org"] != organization_name:
        raise HTTPException(status_code=403, detail="You do not have permission to delete this organization")

    # 1. Delete from Master Database (Organizations)
    delete_result = org_collection.delete_one({"name": organization_name})
    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Organization not found")

    # 2. Delete Admin User
    admin_collection.delete_many({"organization": organization_name})

    # 3. DROP the Dynamic Collection
    db_name = f"org_{organization_name}"
    client.drop_database(db_name)

    return {"message": f"Organization '{organization_name}' and all its data have been deleted."}