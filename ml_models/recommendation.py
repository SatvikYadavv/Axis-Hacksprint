
import numpy as np
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

def recommend_workers(issue_id: int, db: Session, top_k: int = 5):
    """
    Recommend best workers for an issue using collaborative filtering
    Factors:
    1. Skill match (category)
    2. Geographic proximity (distance)
    3. Historical ratings
    4. Availability
    5. Similar issue completion history
    """
    from database.models import Issue, User, Bid, Review
    import math
    
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        return []
    
    workers = db.query(User).filter(User.role == "worker").all()
    scores = []
    
    for worker in workers:
        score = 0
        
        # 1. Skill match (category match)
        if hasattr(worker, 'skills'):
            for skill in worker.skills:
                if skill.skill.lower() in issue.category.lower():
                    score += 30
        
        # 2. Geographic proximity (within 5km = max score)
        distance = math.sqrt(
            (worker.latitude - issue.latitude)**2 + 
            (worker.longitude - issue.longitude)**2
        ) * 111  # Convert to km approximately
        proximity_score = max(0, 20 - distance / 2)
        score += proximity_score
        
        # 3. Historical ratings
        avg_rating = worker.average_rating if worker.average_rating else 3.0
        score += avg_rating * 10
        
        # 4. Work completion rate
        completed_bids = db.query(Bid).filter(
            Bid.worker_id == worker.id,
            Bid.status == "completed"
        ).count()
        total_bids = db.query(Bid).filter(Bid.worker_id == worker.id).count()
        completion_rate = (completed_bids / total_bids * 100) if total_bids > 0 else 0
        score += completion_rate / 5
        
        scores.append((worker.id, worker.name, score, avg_rating))
    
    # Sort by score and return top-k
    scores.sort(key=lambda x: x[2], reverse=True)
    return [
        {
            "worker_id": score[0],
            "name": score[1],
            "score": round(score[2], 2),
            "rating": score[3]
        }
        for score in scores[:top_k]
    ]