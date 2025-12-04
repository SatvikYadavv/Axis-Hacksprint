# fraud_detection.py
import numpy as np
from sklearn.ensemble import IsolationForest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session  # only if you use type hints

from database.models import Bid, Issue  # adjust import path

class FraudDetector:
    """
    Detects fraudulent bids and spam issues using Isolation Forest
    """
    def __init__(self):
        self.bid_detector = IsolationForest(contamination=0.1, random_state=42)
        self.issue_detector = IsolationForest(contamination=0.15, random_state=42)
        self.is_trained = False

    def train_bid_detector(self, db: Session):
        bids = db.query(Bid).all()
        if len(bids) < 10:
            return
        # build X and fit isolation forest here
        self.is_trained = True

    def detect_fraudulent_bid(self, amount: float, timeline_days: float, db: Session) -> bool:
        # rule-based + (optionally) model-based logic
        # uses Bid table
        return False

    def detect_duplicate_issue(self, title: str, latitude: float, longitude: float, db: Session) -> bool:
        # uses Issue table
        return False


fraud_detector = FraudDetector()

def detect_fraudulent_bid(amount: float, timeline_days: float, db: Session) -> bool:
    return fraud_detector.detect_fraudulent_bid(amount, timeline_days, db)

def detect_duplicate_issue(title: str, latitude: float, longitude: float, db: Session) -> bool:
    return fraud_detector.detect_duplicate_issue(title, latitude, longitude, db)