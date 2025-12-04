# heatmap.py
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database.models import Issue

def generate_heatmap(db: Session) -> dict:
    issues = db.query(Issue).filter(Issue.is_spam == False).all()
    if not issues:
        return {"message": "No issues to visualize"}

    grid_size = 0.01
    heatmap_grid = {}
    issue_categories = {}

    for issue in issues:
        grid_x = round(issue.latitude / grid_size) * grid_size
        grid_y = round(issue.longitude / grid_size) * grid_size
        key = (grid_x, grid_y)
        heatmap_grid[key] = heatmap_grid.get(key, 0) + 1

        cat = issue.category or "Other"
        issue_categories.setdefault(cat, {})
        issue_categories[cat][key] = issue_categories[cat].get(key, 0) + 1

    points = [
        {
            "lat": lat,
            "lon": lon,
            "count": count,
            "intensity": min(count / 10, 1.0),
        }
        for (lat, lon), count in heatmap_grid.items()
    ]

    category_stats = {c: sum(d.values()) for c, d in issue_categories.items()}

    return {
        "heatmap_points": sorted(points, key=lambda x: x["count"], reverse=True),
        "total_issues": len(issues),
        "category_breakdown": category_stats,
        "grid_size_km": grid_size * 111,
    }

def predict_issue_demand(db: Session, days_ahead: int = 7) -> dict:
    now = datetime.utcnow()
    issues_recent = db.query(Issue).filter(Issue.created_at >= now - timedelta(days=30)).all()

    daily = {}
    for issue in issues_recent:
        day = issue.created_at.date()
        daily[day] = daily.get(day, 0) + 1

    avg_daily = sum(daily.values()) / len(daily) if daily else 0
    predictions = [
        {
            "date": (now + timedelta(days=i)).date().isoformat(),
            "predicted_issues": int(avg_daily),
        }
        for i in range(1, days_ahead + 1)
    ]
    return {"average_daily_issues": avg_daily, "predictions": predictions}
