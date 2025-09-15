from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="NEXUS API", description="Digital Account & Trial Tracking System")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# JWT Settings
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'nexus-super-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer()

# Enums
class AccountStatus(str, Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"
    DELETED = "Deleted"

class SubscriptionType(str, Enum):
    FREE = "Free"
    TRIAL = "Trial"
    PAID = "Paid"

class CancellationDifficulty(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"
    IMPOSSIBLE = "Impossible"

class TwoFAType(str, Enum):
    NONE = "None"
    SMS = "SMS"
    APP = "App"
    HARDWARE = "Hardware"

class PlatformCategory(str, Enum):
    ENTERTAINMENT = "Entertainment"
    PRODUCTIVITY = "Productivity"
    SOCIAL = "Social"
    FINANCE = "Finance"
    SHOPPING = "Shopping"
    GAMING = "Gaming"
    UTILITIES = "Utilities"
    OTHER = "Other"

class EmailPurpose(str, Enum):
    PERSONAL = "Personal"
    WORK = "Work"
    TRIALS = "Trials"
    SHOPPING = "Shopping"
    THROWAWAY = "Throwaway"

class SecurityStatus(str, Enum):
    SECURE = "Secure"
    COMPROMISED = "Compromised"
    UNKNOWN = "Unknown"

# User Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    email: EmailStr
    hashed_password: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# Email Models
class Email(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    email_address: EmailStr
    provider: str
    purpose: EmailPurpose
    creation_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_primary: bool = False
    associated_phone: Optional[str] = None
    security_status: SecurityStatus = SecurityStatus.UNKNOWN
    notes: Optional[str] = None

class EmailCreate(BaseModel):
    email_address: EmailStr
    provider: str
    purpose: EmailPurpose
    is_primary: bool = False
    associated_phone: Optional[str] = None
    security_status: SecurityStatus = SecurityStatus.UNKNOWN
    notes: Optional[str] = None

# Account Models
class Account(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    platform_name: str
    platform_url: Optional[str] = None
    username: str
    email_used: str  # Email ID
    password: str  # This should be encrypted in production
    password_last_changed: Optional[datetime] = None
    two_fa_enabled: bool = False
    two_fa_type: TwoFAType = TwoFAType.NONE
    account_created_date: Optional[datetime] = None
    last_login_date: Optional[datetime] = None
    account_status: AccountStatus = AccountStatus.ACTIVE
    subscription_type: SubscriptionType = SubscriptionType.FREE
    monthly_cost: Optional[float] = 0.0
    annual_cost: Optional[float] = 0.0
    billing_date: Optional[datetime] = None
    cancellation_url: Optional[str] = None
    cancellation_difficulty: CancellationDifficulty = CancellationDifficulty.EASY
    auto_renewal: bool = False
    renewal_date: Optional[datetime] = None
    notes: Optional[str] = None
    tags: List[str] = []
    archived: bool = False
    platform_category: PlatformCategory = PlatformCategory.OTHER
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AccountCreate(BaseModel):
    platform_name: str
    platform_url: Optional[str] = None
    username: str
    email_used: str
    password: str
    password_last_changed: Optional[datetime] = None
    two_fa_enabled: bool = False
    two_fa_type: TwoFAType = TwoFAType.NONE
    account_created_date: Optional[datetime] = None
    last_login_date: Optional[datetime] = None
    account_status: AccountStatus = AccountStatus.ACTIVE
    subscription_type: SubscriptionType = SubscriptionType.FREE
    monthly_cost: Optional[float] = 0.0
    annual_cost: Optional[float] = 0.0
    billing_date: Optional[datetime] = None
    cancellation_url: Optional[str] = None
    cancellation_difficulty: CancellationDifficulty = CancellationDifficulty.EASY
    auto_renewal: bool = False
    renewal_date: Optional[datetime] = None
    notes: Optional[str] = None
    tags: List[str] = []
    archived: bool = False
    platform_category: PlatformCategory = PlatformCategory.OTHER

# Trial Models
class Trial(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    platform: str  # Account ID
    email_used: str  # Email ID
    trial_type: str
    start_date: datetime
    end_date: datetime
    trial_length_days: int
    price_after_trial: Optional[float] = 0.0
    card_last_four: Optional[str] = None
    cancellation_deadline: Optional[datetime] = None
    is_cancelled: bool = False
    cooldown_period_days: Optional[int] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TrialCreate(BaseModel):
    platform: str
    email_used: str
    trial_type: str
    start_date: datetime
    end_date: datetime
    trial_length_days: int
    price_after_trial: Optional[float] = 0.0
    card_last_four: Optional[str] = None
    cancellation_deadline: Optional[datetime] = None
    is_cancelled: bool = False
    cooldown_period_days: Optional[int] = None

# Dashboard Stats Model
class DashboardStats(BaseModel):
    total_accounts: int
    monthly_spend: float
    active_trials: int
    security_score: float

# Auth helper functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return username
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

async def get_current_user(username: str = Depends(verify_token)):
    user = await db.users.find_one({"username": username})
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return User(**user)

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# Auth Routes
@api_router.post("/register", response_model=Token)
async def register(user: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"$or": [{"username": user.username}, {"email": user.email}]})
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or email already registered")
    
    # Create user
    hashed_password = hash_password(user.password)
    user_dict = user.dict()
    user_dict['hashed_password'] = hashed_password
    del user_dict['password']
    
    new_user = User(**user_dict)
    await db.users.insert_one(new_user.dict())
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.post("/login", response_model=Token)
async def login(user: UserLogin):
    db_user = await db.users.find_one({"username": user.username})
    if not db_user or not verify_password(user.password, db_user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

# Email Routes
@api_router.post("/emails", response_model=Email)
async def create_email(email: EmailCreate, current_user: User = Depends(get_current_user)):
    email_dict = email.dict()
    email_dict['user_id'] = current_user.id
    new_email = Email(**email_dict)
    await db.emails.insert_one(new_email.dict())
    return new_email

@api_router.get("/emails", response_model=List[Email])
async def get_emails(current_user: User = Depends(get_current_user)):
    emails = await db.emails.find({"user_id": current_user.id}).to_list(1000)
    return [Email(**email) for email in emails]

@api_router.get("/emails/{email_id}", response_model=Email)
async def get_email(email_id: str, current_user: User = Depends(get_current_user)):
    email = await db.emails.find_one({"id": email_id, "user_id": current_user.id})
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return Email(**email)

@api_router.put("/emails/{email_id}", response_model=Email)
async def update_email(email_id: str, email_update: EmailCreate, current_user: User = Depends(get_current_user)):
    email = await db.emails.find_one({"id": email_id, "user_id": current_user.id})
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    
    update_dict = email_update.dict()
    await db.emails.update_one({"id": email_id}, {"$set": update_dict})
    
    updated_email = await db.emails.find_one({"id": email_id})
    return Email(**updated_email)

@api_router.delete("/emails/{email_id}")
async def delete_email(email_id: str, current_user: User = Depends(get_current_user)):
    result = await db.emails.delete_one({"id": email_id, "user_id": current_user.id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Email not found")
    return {"message": "Email deleted successfully"}

# Account Routes
@api_router.post("/accounts", response_model=Account)
async def create_account(account: AccountCreate, current_user: User = Depends(get_current_user)):
    account_dict = account.dict()
    account_dict['user_id'] = current_user.id
    new_account = Account(**account_dict)
    await db.accounts.insert_one(new_account.dict())
    return new_account

@api_router.get("/accounts", response_model=List[Account])
async def get_accounts(current_user: User = Depends(get_current_user)):
    accounts = await db.accounts.find({"user_id": current_user.id}).to_list(1000)
    return [Account(**account) for account in accounts]

@api_router.get("/accounts/{account_id}", response_model=Account)
async def get_account(account_id: str, current_user: User = Depends(get_current_user)):
    account = await db.accounts.find_one({"id": account_id, "user_id": current_user.id})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return Account(**account)

@api_router.put("/accounts/{account_id}", response_model=Account)
async def update_account(account_id: str, account_update: AccountCreate, current_user: User = Depends(get_current_user)):
    account = await db.accounts.find_one({"id": account_id, "user_id": current_user.id})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    update_dict = account_update.dict()
    await db.accounts.update_one({"id": account_id}, {"$set": update_dict})
    
    updated_account = await db.accounts.find_one({"id": account_id})
    return Account(**updated_account)

@api_router.delete("/accounts/{account_id}")
async def delete_account(account_id: str, current_user: User = Depends(get_current_user)):
    result = await db.accounts.delete_one({"id": account_id, "user_id": current_user.id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Account not found")
    return {"message": "Account deleted successfully"}

# Trial Routes
@api_router.post("/trials", response_model=Trial)
async def create_trial(trial: TrialCreate, current_user: User = Depends(get_current_user)):
    trial_dict = trial.dict()
    trial_dict['user_id'] = current_user.id
    new_trial = Trial(**trial_dict)
    await db.trials.insert_one(new_trial.dict())
    return new_trial

@api_router.get("/trials", response_model=List[Trial])
async def get_trials(current_user: User = Depends(get_current_user)):
    trials = await db.trials.find({"user_id": current_user.id}).to_list(1000)
    return [Trial(**trial) for trial in trials]

@api_router.get("/trials/{trial_id}", response_model=Trial)
async def get_trial(trial_id: str, current_user: User = Depends(get_current_user)):
    trial = await db.trials.find_one({"id": trial_id, "user_id": current_user.id})
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")
    return Trial(**trial)

@api_router.put("/trials/{trial_id}", response_model=Trial)
async def update_trial(trial_id: str, trial_update: TrialCreate, current_user: User = Depends(get_current_user)):
    trial = await db.trials.find_one({"id": trial_id, "user_id": current_user.id})
    if not trial:
        raise HTTPException(status_code=404, detail="Trial not found")
    
    update_dict = trial_update.dict()
    await db.trials.update_one({"id": trial_id}, {"$set": update_dict})
    
    updated_trial = await db.trials.find_one({"id": trial_id})
    return Trial(**updated_trial)

@api_router.delete("/trials/{trial_id}")
async def delete_trial(trial_id: str, current_user: User = Depends(get_current_user)):
    result = await db.trials.delete_one({"id": trial_id, "user_id": current_user.id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Trial not found")
    return {"message": "Trial deleted successfully"}

# Dashboard Route
@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(current_user: User = Depends(get_current_user)):
    # Get total accounts
    total_accounts = await db.accounts.count_documents({"user_id": current_user.id})
    
    # Calculate monthly spend
    accounts = await db.accounts.find({"user_id": current_user.id}).to_list(1000)
    monthly_spend = sum(account.get("monthly_cost", 0) or 0 for account in accounts)
    
    # Get active trials
    active_trials = await db.trials.count_documents({"user_id": current_user.id, "is_cancelled": False})
    
    # Calculate basic security score (placeholder logic)
    security_score = 75.0  # This would be calculated based on 2FA, password strength, etc.
    
    return DashboardStats(
        total_accounts=total_accounts,
        monthly_spend=monthly_spend,
        active_trials=active_trials,
        security_score=security_score
    )

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()