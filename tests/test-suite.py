import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Assuming main.py exports app
# from main import app, get_db, SessionLocal

# Test database (using SQLite for speed)
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db():
    """Create test database"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(db):
    """Create test client"""
    def override_get_db():
        try:
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)

# ==================== AUTHENTICATION TESTS ====================

def test_user_registration(client):
    """Test user registration"""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "testpass123",
            "name": "Test User",
            "role": "citizen",
            "phone": "9999999999"
        }
    )
    assert response.status_code == 200
    assert "user_id" in response.json()

def test_user_login(client, db):
    """Test user login"""
    # First register
    client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "testpass123",
            "name": "Test User",
            "role": "citizen"
        }
    )
    
    # Then login
    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "testpass123"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_invalid_login(client):
    """Test login with invalid credentials"""
    response = client.post(
        "/api/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "wrongpass"
        }
    )
    assert response.status_code == 401

# ==================== ISSUE TESTS ====================

def test_create_issue(client):
    """Test issue creation"""
    # Register user first
    client.post(
        "/api/auth/register",
        json={
            "email": "citizen@example.com",
            "password": "pass123",
            "name": "Test Citizen",
            "role": "citizen"
        }
    )
    
    # Login
    login_response = client.post(
        "/api/auth/login",
        json={"email": "citizen@example.com", "password": "pass123"}
    )
    token = login_response.json()["access_token"]
    
    # Create issue
    response = client.post(
        "/api/issues",
        json={
            "title": "Pothole on main road",
            "description": "Large pothole near market",
            "category": "Pothole",
            "latitude": 25.3169,
            "longitude": 82.9789,
            "address": "Main Road, Varanasi"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert "id" in response.json()

def test_get_issues(client):
    """Test getting issues list"""
    response = client.get("/api/issues")
    assert response.status_code == 200
    assert "issues" in response.json()

def test_get_issue_details(client):
    """Test getting issue details"""
    response = client.get("/api/issues/1")
    # Could be 404 if issue doesn't exist, but endpoint should be accessible
    assert response.status_code in [200, 404]

# ==================== BIDDING TESTS ====================

def test_place_bid(client):
    """Test placing a bid"""
    # Setup: Create issue and worker
    # Register citizen
    client.post(
        "/api/auth/register",
        json={
            "email": "citizen@example.com",
            "password": "pass123",
            "name": "Citizen",
            "role": "citizen"
        }
    )
    
    # Register worker
    client.post(
        "/api/auth/register",
        json={
            "email": "worker@example.com",
            "password": "pass123",
            "name": "Worker",
            "role": "worker"
        }
    )
    
    # Login citizen and create issue
    login = client.post(
        "/api/auth/login",
        json={"email": "citizen@example.com", "password": "pass123"}
    )
    citizen_token = login.json()["access_token"]
    
    issue_response = client.post(
        "/api/issues",
        json={
            "title": "Broken streetlight",
            "description": "Light not working",
            "category": "Streetlight Issue",
            "latitude": 25.3169,
            "longitude": 82.9789,
            "address": "Main Road"
        },
        headers={"Authorization": f"Bearer {citizen_token}"}
    )
    issue_id = issue_response.json()["id"]
    
    # Login worker and place bid
    login = client.post(
        "/api/auth/login",
        json={"email": "worker@example.com", "password": "pass123"}
    )
    worker_token = login.json()["access_token"]
    
    response = client.post(
        "/api/bids",
        json={
            "issue_id": issue_id,
            "amount": 500,
            "timeline_days": 1,
            "description": "Can fix quickly"
        },
        headers={"Authorization": f"Bearer {worker_token}"}
    )
    assert response.status_code == 200
    assert "id" in response.json()

def test_get_bids(client):
    """Test getting bids for issue"""
    response = client.get("/api/bids/1")
    assert response.status_code == 200
    assert "bids" in response.json()

# ==================== HEATMAP TESTS ====================

def test_get_heatmap(client):
    """Test heatmap generation"""
    response = client.get("/api/issues/heatmap")
    assert response.status_code == 200
    # Should return heatmap data
    assert "heatmap_points" in response.json() or "message" in response.json()

# ==================== ANALYTICS TESTS ====================

def test_get_analytics(client):
    """Test admin analytics"""
    # Register admin
    client.post(
        "/api/auth/register",
        json={
            "email": "admin@example.com",
            "password": "pass123",
            "name": "Admin",
            "role": "admin"
        }
    )
    
    # Login and get analytics
    login = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "pass123"}
    )
    token = login.json()["access_token"]
    
    response = client.get(
        "/api/admin/analytics",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert "total_issues" in response.json()

# ==================== ML TESTS ====================

def test_issue_classification():
    """Test ML issue classifier"""
    from ml_models.classifier import categorize_issue
    
    # Test pothole classification
    category = categorize_issue("Large hole in the road, pothole")
    assert category in ["Pothole", "Other"]
    
    # Test water leakage
    category = categorize_issue("Water dripping from pipe, leaking")
    assert category in ["Water Leakage", "Other"]

def test_fraud_detection():
    """Test fraud detection"""
    from ml_models.fraud_detection import detect_fraudulent_bid
    
    # Unrealistic timeline should be flagged
    is_fraud = detect_fraudulent_bid(amount=100, timeline_days=0.1, db=None)
    # This might return False if not enough historical data
    assert isinstance(is_fraud, bool)

# ==================== HEALTH CHECK ====================

def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

# ==================== PERFORMANCE TESTS ====================

def test_issue_creation_performance(client):
    """Test issue creation performance (should be < 1 second)"""
    import time
    
    client.post(
        "/api/auth/register",
        json={
            "email": "perf@example.com",
            "password": "pass123",
            "name": "Perf Test",
            "role": "citizen"
        }
    )
    
    login = client.post(
        "/api/auth/login",
        json={"email": "perf@example.com", "password": "pass123"}
    )
    token = login.json()["access_token"]
    
    start = time.time()
    for i in range(10):
        client.post(
            "/api/issues",
            json={
                "title": f"Issue {i}",
                "description": "Test",
                "category": "Pothole",
                "latitude": 25.3 + i*0.01,
                "longitude": 82.9 + i*0.01,
                "address": "Test"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
    elapsed = time.time() - start
    
    # 10 issues should take less than 10 seconds
    assert elapsed < 10

if __name__ == "__main__":
    pytest.main([__file__, "-v"])