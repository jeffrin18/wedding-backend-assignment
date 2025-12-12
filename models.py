from pydantic import BaseModel, EmailStr

# Data required to Create an Organization [cite: 68-71]
class OrgCreate(BaseModel):
    organization_name: str
    email: EmailStr
    password: str

# Data required for Admin Login [cite: 107-109]
class AdminLogin(BaseModel):
    email: EmailStr
    password: str