import numpy as np
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session


def calculate_issue_urgency(issue) -> int:
    """
    Calculate urgency level (0-5) based on:
    - Category (some categories more urgent)
    - Time since creation
    - Number of pending bids
    """
    urgency = 2  # Base level
    
    # Category weights
    category_weights = {
        "Streetlight Issue": 5,
        "Drainage Problem": 4,
        "Pothole": 3,
        "Water Leakage": 4,
        "Garbage Overflow": 2,
        "Other": 1
    }
    
    urgency += category_weights.get(issue.category, 1)
    
    # Age weight (older issues = higher urgency)
    age_hours = (datetime.utcnow() - issue.created_at).total_seconds() / 3600
    if age_hours > 72:
        urgency += 1
    
    return min(urgency, 5)

