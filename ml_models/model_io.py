import numpy as np
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session




def save_models(model_dir: str = "models/"):
    """Save trained models to disk for persistence"""
    os.makedirs(model_dir, exist_ok=True)
    
    # Save classifier
    with open(f"{model_dir}/issue_classifier.pkl", "wb") as f:
        pickle.dump(issue_classifier, f)
    
    print(f"✅ Models saved to {model_dir}")

def load_models(model_dir: str = "models/"):
    """Load trained models from disk"""
    global issue_classifier
    
    try:
        with open(f"{model_dir}/issue_classifier.pkl", "rb") as f:
            issue_classifier = pickle.load(f)
        print(f"✅ Models loaded from {model_dir}")
    except FileNotFoundError:
        print("⚠️ Models not found, will train on first use")
