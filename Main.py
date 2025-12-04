"""
Community Problem Reverse Bidding Platform - Backend
Main FastAPI Application
"""

from fastapi import FastAPI, Depends, HTTPException, WebSocket, UploadFile, File, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import jwt
from jwt import ExpiredSignatureError, InvalidTokenError

# Load environment variables
load_dotenv()

# Config / secrets
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = int(os.getenv("ACCESS_TOKEN_EXPIRE_HOURS", "24"))

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:Satvik8175@localhost:5432/bytea_platform")
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Community Problem Reverse Bidding Platform",
    description="API for reporting local issues and competitive bidding system",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
from database.models import Base
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- JWT helpers using PyJWT ----------------

def create_access_token(identity: int, expires_delta: timedelta | None = None) -> str:
    expire = datetime.utcnow() + (expires_delta if expires_delta else timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS))
    payload = {"user_id": identity, "exp": expire}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    # PyJWT returns str for encode in v2.x
    return token

def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

def get_current_user_id(authorization: str | None = Header(None), db: Session = Depends(get_db)) -> int:
    """
    Dependency to extract user id from Authorization header.
    Expects header: Authorization: Bearer <token>
    Returns: user id (int) if token valid and user exists.
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Authorization header must be 'Bearer <token>'")

    token = parts[1]
    payload = decode_access_token(token)
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    # Optionally verify user exists in DB
    from database.models import User
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user_id

# ==================== AUTHENTICATION ROUTES ====================

from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str  # "citizen", "worker", "admin"
    phone: str | None = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

@app.post("/api/auth/register")
def register(user: UserRegister, db: Session = Depends(get_db)):
    """Register new user"""
    from database.models import User

    # Check if user exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create new user
    hashed_password = pwd_context.hash(user.password)
    new_user = User(
        email=user.email,
        password=hashed_password,
        name=user.name,
        role=user.role,
        phone=user.phone,
        created_at=datetime.utcnow()
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully", "user_id": new_user.id}

@app.post("/api/auth/login")
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and return JWT token"""
    from database.models import User

    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not pwd_context.verify(credentials.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(
        identity=user.id,
        expires_delta=timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "role": user.role
        }
    }

# ==================== ISSUE ROUTES ====================

class IssueCreate(BaseModel):
    title: str
    description: str
    category: str
    latitude: float
    longitude: float
    address: str

class IssueUpdate(BaseModel):
    status: str

@app.post("/api/issues")
def create_issue(
    issue: IssueCreate,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """Report a new issue"""
    from database.models import Issue
    from ml_models.classifier import categorize_issue
    from ml_models.fraud_detection import detect_duplicate_issue

    # Auto-categorize issue using ML
    predicted_category = categorize_issue(f"{issue.title} {issue.description}")

    # Check for duplicate/spam issues
    is_spam = detect_duplicate_issue(
        title=issue.title,
        latitude=issue.latitude,
        longitude=issue.longitude,
        db=db
    )

    new_issue = Issue(
        citizen_id=current_user_id,
        title=issue.title,
        description=issue.description,
        category=predicted_category,
        latitude=issue.latitude,
        longitude=issue.longitude,
        address=issue.address,
        status="open",
        is_spam=is_spam,
        created_at=datetime.utcnow()
    )

    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)

    return {
        "id": new_issue.id,
        "message": "Issue reported successfully",
        "is_spam": is_spam,
        "category": predicted_category
    }

@app.get("/api/issues")
def get_issues(
    skip: int = 0,
    limit: int = 20,
    category: str | None = None,
    db: Session = Depends(get_db)
):
    """Get all issues with optional filtering"""
    from database.models import Issue

    query = db.query(Issue).filter(Issue.is_spam == False)

    if category:
        query = query.filter(Issue.category == category)

    issues = query.offset(skip).limit(limit).all()
    total = query.count()

    return {
        "total": total,
        "issues": [
            {
                "id": issue.id,
                "title": issue.title,
                "category": issue.category,
                "status": issue.status,
                "location": {"lat": issue.latitude, "lon": issue.longitude},
                "created_at": issue.created_at
            }
            for issue in issues
        ]
    }

@app.get("/api/issues/{issue_id}")
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    """Get issue details"""
    from database.models import Issue

    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    return {
        "id": issue.id,
        "title": issue.title,
        "description": issue.description,
        "category": issue.category,
        "status": issue.status,
        "location": {
            "address": issue.address,
            "latitude": issue.latitude,
            "longitude": issue.longitude
        },
        "citizen": {"id": issue.citizen_id, "name": issue.citizen.name},
        "created_at": issue.created_at,
        "updated_at": issue.updated_at
    }

@app.put("/api/issues/{issue_id}")
def update_issue(
    issue_id: int,
    update: IssueUpdate,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """Update issue status"""
    from database.models import Issue

    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    if issue.citizen_id != current_user_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    issue.status = update.status
    issue.updated_at = datetime.utcnow()
    db.commit()

    return {"message": "Issue updated successfully"}

# ==================== BIDDING ROUTES ====================

class BidCreate(BaseModel):
    issue_id: int
    amount: float
    timeline_days: int
    description: str

@app.post("/api/bids")
def place_bid(
    bid: BidCreate,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """Place a bid on an issue"""
    from database.models import Bid
    from ml_models.fraud_detection import detect_fraudulent_bid

    # Detect fraudulent bids
    is_fraudulent = detect_fraudulent_bid(
        amount=bid.amount,
        timeline_days=bid.timeline_days,
        db=db
    )

    new_bid = Bid(
        issue_id=bid.issue_id,
        worker_id=current_user_id,
        amount=bid.amount,
        timeline_days=bid.timeline_days,
        description=bid.description,
        status="pending",
        is_fraudulent=is_fraudulent,
        created_at=datetime.utcnow()
    )

    db.add(new_bid)
    db.commit()
    db.refresh(new_bid)

    return {
        "id": new_bid.id,
        "message": "Bid placed successfully",
        "is_flagged": is_fraudulent
    }

@app.get("/api/bids/{issue_id}")
def get_bids(issue_id: int, db: Session = Depends(get_db)):
    """Get all bids for an issue"""
    from database.models import Bid

    bids = db.query(Bid).filter(
        Bid.issue_id == issue_id,
        Bid.is_fraudulent == False
    ).order_by(Bid.amount.asc()).all()  # Lowest bid first

    return {
        "issue_id": issue_id,
        "total_bids": len(bids),
        "bids": [
            {
                "id": bid.id,
                "worker": {"id": bid.worker_id, "name": bid.worker.name},
                "amount": bid.amount,
                "timeline_days": bid.timeline_days,
                "description": bid.description,
                "created_at": bid.created_at
            }
            for bid in bids
        ]
    }

@app.put("/api/bids/{bid_id}/accept")
def accept_bid(
    bid_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """Accept a bid (Citizen only)"""
    from database.models import Bid, Issue, Transaction

    bid = db.query(Bid).filter(Bid.id == bid_id).first()
    if not bid:
        raise HTTPException(status_code=404, detail="Bid not found")

    issue = bid.issue
    if issue.citizen_id != current_user_id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # Update bid status
    bid.status = "accepted"
    issue.status = "assigned"

    # Create transaction
    transaction = Transaction(
        issue_id=issue.id,
        bid_id=bid.id,
        citizen_id=current_user_id,
        worker_id=bid.worker_id,
        amount=bid.amount,
        status="created",
        created_at=datetime.utcnow()
    )

    db.add(transaction)
    db.commit()

    return {"message": "Bid accepted successfully", "transaction_id": transaction.id}

# ==================== HEATMAP & ANALYTICS ====================

@app.get("/api/issues/heatmap")
def get_heatmap(db: Session = Depends(get_db)):
    """Get heatmap data for issue distribution"""
    from ml_models.heatmap import generate_heatmap

    heatmap_data = generate_heatmap(db)
    return heatmap_data

from sqlalchemy import func


@app.get("/api/admin/analytics")
def get_analytics(
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    """Get platform analytics (Admin only)"""
    from database.models import User, Issue, Bid, Transaction
    # Optionally verify admin role
    user = db.query(User).filter(User.id == current_user_id).first()
    if not user or user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    total_issues = db.query(Issue).count()
    resolved_issues = db.query(Issue).filter(Issue.status == "completed").count()
    total_bids = db.query(Bid).count()
    total_workers = db.query(User).filter(User.role == "worker").count()
    total_citizens = db.query(User).filter(User.role == "citizen").count()
    # SQLAlchemy sum handling:
    total_revenue = db.query(Transaction).filter(Transaction.status == "completed").with_entities(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).scalar()  # safe sum or 0

    return {
        "total_issues": total_issues,
        "resolved_issues": resolved_issues,
        "resolution_rate": f"{(resolved_issues/total_issues*100) if total_issues > 0 else 0:.2f}%",
        "total_bids": total_bids,
        "total_workers": total_workers,
        "total_citizens": total_citizens,
        "total_revenue": total_revenue
    }

# ==================== FILE UPLOAD ====================

@app.post("/api/issues/{issue_id}/upload")
async def upload_issue_image(
    issue_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload image for issue"""
    import shutil
    from pathlib import Path

    # Create uploads directory
    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)

    # Save file
    file_path = upload_dir / f"{issue_id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"message": "Image uploaded", "file_path": str(file_path)}

# ==================== WEBSOCKET (Real-time notifications) ====================

from fastapi import WebSocketDisconnect

@app.websocket("/ws/issues/{issue_id}")
async def websocket_endpoint(websocket: WebSocket, issue_id: int):
    """WebSocket for real-time issue updates"""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Broadcast update to all connected clients
            # In production, use Redis for better scaling
            await websocket.send_json({
                "issue_id": issue_id,
                "update": data,
                "timestamp": datetime.utcnow().isoformat()
            })
    except WebSocketDisconnect:
        pass

# ==================== HEALTH CHECK ====================

@app.get("/health")
def health_check():
    return {"status": "ok", "timestamp": datetime.utcnow()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
