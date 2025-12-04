# 🏗️ Community Problem Reverse Bidding Platform

A fully functional web application where citizens report local infrastructure issues (potholes, water leaks, garbage, etc.) and nearby workers bid competitively to fix them. Built with **Python FastAPI, Machine Learning, and modern open-source technologies**.

## 📋 Project Overview

**Problem**: Citizens struggle to report local issues properly, and resolution is slow and inefficient.

**Solution**: A transparent, community-driven platform with:
- ✅ Real-time issue reporting with geolocation
- ✅ Reverse bidding system (workers compete on price/time)
- ✅ AI-powered issue classification
- ✅ Fraud detection and duplicate detection
- ✅ Geographic heatmaps for issue hotspots
- ✅ Worker recommendation engine
- ✅ Real-time notifications (WebSockets)
- ✅ Transparent ratings & reviews
- ✅ Payment integration (Razorpay)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- Node.js 16+ (for frontend)
- Docker & Docker Compose (optional)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repo-url>
cd bytea-platform

# Start all services
docker-compose up

# Access:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - PgAdmin: http://localhost:5050
```

### Option 2: Manual Setup

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup PostgreSQL
createdb bytea_platform

# 4. Configure environment
cp .env.example .env
# Edit .env with your settings

# 5. Run migrations
alembic upgrade head

# 6. Start server
uvicorn main:app --reload

# 7. Frontend (in separate terminal)
cd frontend
npm install
npm start
```

---

## 🏗️ Project Structure

```
bytea-platform/
├── main.py                    # FastAPI application entry point
├── database/
│   └── models.py             # SQLAlchemy ORM models
├── ml_models/
│   ├── classifier.py         # NLP-based issue classification
│   ├── fraud_detection.py    # Anomaly detection
│   └── heatmap.py            # Geographic heatmap generation
├── services/
│   ├── payment_service.py    # Razorpay integration
│   ├── notification_service.py # WebSocket & SMS
│   └── recommendation_engine.py # Worker matching
├── tests/
│   └── test_suite.py         # Comprehensive tests
├── frontend/                 # React application
├── requirements.txt          # Python dependencies
├── docker-compose.yml        # Docker configuration
├── Dockerfile               # Backend Docker image
├── .env.example            # Environment template
└── README.md               # This file
```

---

## 📡 API Endpoints

### Authentication
```
POST   /api/auth/register        # Register new user
POST   /api/auth/login           # Login user
```

### Issues
```
POST   /api/issues                # Report new issue
GET    /api/issues                # List all issues
GET    /api/issues/{id}           # Get issue details
PUT    /api/issues/{id}           # Update issue status
GET    /api/issues/heatmap        # Get heatmap data
POST   /api/issues/{id}/upload    # Upload issue image
```

### Bidding
```
POST   /api/bids                  # Place a bid
GET    /api/bids/{issue_id}       # Get bids for issue
PUT    /api/bids/{id}/accept      # Accept bid
```

### Workers
```
GET    /api/workers               # List all workers
GET    /api/workers/{id}          # Worker profile
GET    /api/workers/recommend/{issue_id}  # Recommend workers
```

### Payments
```
POST   /api/payments/create-order # Create payment order
POST   /api/payments/verify       # Verify payment
```

### Admin
```
GET    /api/admin/analytics       # Platform analytics
GET    /api/admin/verify/issues   # Issues pending verification
PUT    /api/admin/verify/issue/{id}  # Verify/reject issue
```

---

## 🤖 Machine Learning Features

### 1. Issue Classification (NLP)
- **Algorithm**: Naive Bayes with TF-IDF
- **Categories**: Pothole, Water Leakage, Garbage, Streetlight, Drainage, Other
- **Input**: Issue title + description
- **Output**: Predicted category with confidence

```python
from ml_models.classifier import categorize_issue
category = categorize_issue("Large hole in the road")
# Returns: "Pothole"
```

### 2. Fraud Detection
- **Algorithm**: Isolation Forest (Anomaly Detection)
- **Detects**:
  - Suspiciously low bids (< 10% of average)
  - Unrealistic timelines (< 0.5 days)
  - Duplicate issues (same location, title)
  - Spam submissions (too short text)

```python
from ml_models.fraud_detection import detect_fraudulent_bid
is_fraud = detect_fraudulent_bid(amount=50, timeline_days=0.2, db=db)
```

### 3. Heatmap Generation
- **Geographic Clustering**: 1km grid cells
- **Visualization**: Folium integration
- **Data**: Issue density, category breakdown
- **Use**: Identify hotspots for government intervention

```python
from ml_models.heatmap import generate_heatmap
heatmap = generate_heatmap(db)
# Returns: Grid with issue counts and locations
```

### 4. Worker Recommendation
- **Collaborative Filtering**
- **Factors**: 
  - Skill match (category)
  - Location proximity (< 5km)
  - Historical ratings
  - Completion rate
  - Similar issue history

```python
from ml_models.recommendation import recommend_workers
workers = recommend_workers(issue_id=1, db=db, top_k=5)
```

### 5. Demand Prediction
- **Time-series Analysis**
- **Predicts**: Issues expected in next 7 days
- **Uses**: Average daily patterns from last 30 days

---

## 💾 Database Schema

### Core Tables

**Users**
```sql
- id (PK)
- email, password, name, phone
- role (citizen, worker, admin)
- kyc_verified, average_rating
- created_at, updated_at
```

**Issues**
```sql
- id (PK), citizen_id (FK)
- title, description, category
- latitude, longitude, address
- status (open, assigned, in_progress, completed)
- is_spam, urgency_level, predicted_duration
- created_at, updated_at, completed_at
```

**Bids**
```sql
- id (PK), issue_id (FK), worker_id (FK)
- amount, timeline_days, description
- status (pending, accepted, rejected, completed)
- is_fraudulent
```

**Transactions**
```sql
- id (PK), issue_id (FK), bid_id (FK)
- citizen_id (FK), worker_id (FK)
- amount, status, payment_method
- escrow_held, created_at, completed_at
```

**Reviews**
```sql
- id (PK), issue_id (FK), worker_id (FK)
- rating (1-5), comment
- quality_score, timeliness_score, professionalism_score
```

---

## 🔐 Authentication & Security

- **JWT Tokens**: Secure API authentication
- **Password Hashing**: bcrypt with salt
- **CORS**: Configured for frontend
- **Rate Limiting**: Prevent abuse
- **Input Validation**: Pydantic models
- **SQL Injection Prevention**: SQLAlchemy ORM

```python
# Example: Register and Login
POST /api/auth/register
{
  "email": "citizen@example.com",
  "password": "secure_password",
  "name": "John Doe",
  "role": "citizen",
  "phone": "9999999999"
}

# Returns: {"message": "...", "user_id": 1}

POST /api/auth/login
{
  "email": "citizen@example.com",
  "password": "secure_password"
}

# Returns: {"access_token": "jwt_token", "token_type": "bearer", "user": {...}}
```

---

## 💳 Payment Integration (Razorpay)

### Setup
1. Create Razorpay account
2. Get API keys from dashboard
3. Add to `.env`:
   ```
   RAZORPAY_KEY_ID=your_key
   RAZORPAY_KEY_SECRET=your_secret
   ```

### Payment Flow
```
1. Citizen accepts bid
2. Create payment order via Razorpay
3. Citizen completes payment
4. Verify payment signature
5. Release funds to worker (escrow)
```

### API Usage
```python
POST /api/payments/create-order
{
  "transaction_id": 123,
  "amount": 1000,
  "description": "Pothole repair"
}

POST /api/payments/verify
{
  "payment_id": "pay_xxx",
  "order_id": "order_xxx",
  "signature": "sig_xxx",
  "transaction_id": 123
}
```

---

## 🧪 Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test
```bash
pytest tests/test_suite.py::test_user_registration -v
```

### Coverage Report
```bash
pytest --cov=app tests/
```

### Test Categories
- ✅ Authentication (registration, login)
- ✅ Issue Management (create, list, update)
- ✅ Bidding System (place bid, get bids)
- ✅ ML Models (classification, fraud detection)
- ✅ Heatmap Generation
- ✅ Analytics
- ✅ Performance (< 1s per operation)

---

## 📊 Key Metrics & Analytics

### Dashboard Endpoints
```python
GET /api/admin/analytics
{
  "total_issues": 150,
  "resolved_issues": 120,
  "resolution_rate": "80.00%",
  "total_bids": 450,
  "total_workers": 50,
  "total_citizens": 500,
  "total_revenue": 75000
}
```

### Heatmap Example
```python
GET /api/issues/heatmap
{
  "heatmap_points": [
    {"lat": 25.32, "lon": 82.98, "count": 15, "intensity": 1.0},
    {"lat": 25.33, "lon": 82.99, "count": 8, "intensity": 0.53}
  ],
  "category_breakdown": {
    "Pothole": 75,
    "Water Leakage": 40,
    "Garbage": 25,
    "Streetlight": 10
  }
}
```

---

## 🌍 Deployment

### Docker Deployment
```bash
# Build images
docker-compose build

# Run services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

### Production Checklist
- [ ] Change `DEBUG=False` in `.env`
- [ ] Generate strong `SECRET_KEY`
- [ ] Use production PostgreSQL database
- [ ] Configure ALLOWED_ORIGINS for CORS
- [ ] Setup SSL/TLS certificates
- [ ] Configure environment variables
- [ ] Enable rate limiting
- [ ] Setup monitoring & logging
- [ ] Configure backups
- [ ] Use reverse proxy (Nginx)

### Deployment Platforms
- **Heroku**: `heroku create` + `git push heroku main`
- **AWS**: EC2 + RDS + ALB
- **DigitalOcean**: App Platform + Managed Database
- **Google Cloud**: Cloud Run + Cloud SQL

---

## 📚 Technology Stack

### Backend
- **Framework**: FastAPI
- **ORM**: SQLAlchemy
- **Database**: PostgreSQL
- **Auth**: JWT (python-jose)
- **Password**: bcrypt
- **Validation**: Pydantic

### Machine Learning
- **Classification**: scikit-learn (Naive Bayes)
- **Anomaly Detection**: Isolation Forest
- **Vectorization**: TF-IDF
- **Data**: Pandas, NumPy
- **Geospatial**: Geopy, Shapely

### Frontend
- **Framework**: React
- **Styling**: Tailwind CSS
- **Http**: Axios
- **Maps**: Leaflet / Google Maps API

### DevOps
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Database**: PostgreSQL
- **API Docs**: Swagger/OpenAPI

---

## 🚦 API Rate Limiting

Protect against abuse:
```python
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.util import get_remote_address

@app.get("/api/issues")
@limiter.limit("100/minute")
async def get_issues(request: Request):
    # Returns 429 if limit exceeded
    pass
```

---

## 📝 Environment Variables

See `.env.example` for complete list:
```env
DATABASE_URL=postgresql://...
SECRET_KEY=your-secret-key
JWT_EXPIRATION_HOURS=24
RAZORPAY_KEY_ID=...
RAZORPAY_KEY_SECRET=...
GOOGLE_MAPS_API_KEY=...
```

---

## 🤝 Contributing

1. Fork repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📖 Documentation

- **API Docs**: Visit `http://localhost:8000/docs`
- **Database Schema**: See `database/models.py`
- **ML Models**: See `ml_models/` directory
- **Setup Guide**: See `setup-guide.md`

---

## 🐛 Troubleshooting

### Issue: PostgreSQL connection error
```bash
# Check if PostgreSQL is running
psql --version

# Create database
createdb bytea_platform

# Check connection
psql -U postgres -d bytea_platform
```

### Issue: Port already in use
```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Issue: JWT token expired
- Refresh token or re-login
- Adjust `JWT_EXPIRATION_HOURS` in `.env`

### Issue: ML models not classifying correctly
- Add more training data in `classifier.py`
- Retrain: `python -c "from ml_models.classifier import issue_classifier; issue_classifier.train()"`

---

## 📄 License

MIT License - See LICENSE file

---

## 👥 Team

**By ByTea (Axis HackSprint)**
- Team Leader: Satvik Yadav
- Members: Rani Rajput, Neha Kushwaha, Pratik Uppadhyay
- College: Kanpur Institute Of Technology

---

## 🎯 Future Enhancements

- [ ] Mobile app (React Native)
- [ ] Advanced analytics dashboard
- [ ] Escrow payment system
- [ ] Multi-language support
- [ ] SMS/WhatsApp notifications
- [ ] Government integration
- [ ] Gamification rewards
- [ ] ML model improvements

---

## 📞 Support

- Issues: GitHub Issues
- Discussions: GitHub Discussions
- Email: support@bytea.com

---

**Happy Coding! 🚀**
