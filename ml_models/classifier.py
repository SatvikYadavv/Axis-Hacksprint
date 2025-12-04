import numpy as np
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

# ==================== ISSUE CLASSIFIER (NLP) ====================

class IssueClassifier:
    """
    Categorizes issues into predefined categories using Naive Bayes
    Categories: Pothole, Water Leakage, Garbage, Streetlight, Drainage, Other
    """
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=1000, lowercase=True)
        self.classifier = MultinomialNB()
        self.categories = [
            "Pothole", 
            "Water Leakage", 
            "Garbage Overflow", 
            "Streetlight Issue", 
            "Drainage Problem",
            "Other"
        ]
        self.is_trained = False
    
    def train(self):
        """Train classifier with predefined examples"""
        training_data = [
            # Potholes
            ("road has big hole very deep pothole damaged", "Pothole"),
            ("broken asphalt hole in street", "Pothole"),
            ("large pit crater in road surface", "Pothole"),
            
            # Water Leakage
            ("water dripping from pipe leaking", "Water Leakage"),
            ("broken tap water wasting", "Water Leakage"),
            ("pipeline burst water overflow", "Water Leakage"),
            
            # Garbage
            ("garbage pile rubbish overflow", "Garbage Overflow"),
            ("trash scattered dirty road", "Garbage Overflow"),
            ("waste dump area filthy", "Garbage Overflow"),
            
            # Streetlight
            ("streetlight broken not working dark", "Streetlight Issue"),
            ("street light off bulb damaged", "Streetlight Issue"),
            ("lamp post broken electricity", "Streetlight Issue"),
            
            # Drainage
            ("drain clogged blocked overflow", "Drainage Problem"),
            ("sewage backup water stagnant", "Drainage Problem"),
            ("drainage line problem clogged", "Drainage Problem"),
            
            # Other
            ("issue in area problem", "Other"),
            ("broken wall cracked", "Other"),
        ]
        
        texts = [text for text, _ in training_data]
        labels = [label for _, label in training_data]
        
        X = self.vectorizer.fit_transform(texts)
        self.classifier.fit(X, labels)
        self.is_trained = True
        
        print("✅ Issue classifier trained")
    
    def predict(self, text):
        """Predict category for given issue text"""
        if not self.is_trained:
            self.train()
        
        X = self.vectorizer.transform([text])
        prediction = self.classifier.predict(X)[0]
        confidence = self.classifier.predict_proba(X).max()
        
        return prediction if confidence > 0.3 else "Other"

# Global classifier instance
issue_classifier = IssueClassifier()
issue_classifier.train()

def categorize_issue(issue_text: str) -> str:
    """Categorize issue using ML classifier"""
    return issue_classifier.predict(issue_text)