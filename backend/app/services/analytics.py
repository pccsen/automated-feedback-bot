"""
Analytics service for generating feedback reports.
"""
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from app.models import Feedback, Purchase, User
from app.schemas.analytics import AnalyticsReport, KeywordFrequency
from typing import List
import re
from collections import Counter


class AnalyticsService:
    """Service for generating analytics reports."""
    
    def generate_weekly_report(
        self,
        db: Session,
        start_date: datetime = None,
        end_date: datetime = None
    ) -> AnalyticsReport:
        """
        Generate weekly aggregated analytics report.
        
        Args:
            db: Database session
            start_date: Start of report period (defaults to 7 days ago)
            end_date: End of report period (defaults to now)
            
        Returns:
            AnalyticsReport with aggregated data
        """
        # Default to last 7 days if not specified
        if end_date is None:
            end_date = datetime.now(timezone.utc)
        if start_date is None:
            start_date = end_date - timedelta(days=7)
        
        # Get all feedbacks in the period
        feedbacks = db.query(Feedback).filter(
            and_(
                Feedback.created_at >= start_date,
                Feedback.created_at <= end_date
            )
        ).all()
        
        # Calculate metrics
        total_feedback_count = len(feedbacks)
        
        if total_feedback_count == 0:
            return AnalyticsReport(
                period_start=start_date,
                period_end=end_date,
                total_feedback_count=0,
                average_rating=0.0,
                rating_distribution={1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
                most_frequent_keywords=[],
                total_users=0,
                feedback_rate=0.0
            )
        
        # Calculate average rating
        total_rating = sum(f.rating for f in feedbacks)
        average_rating = total_rating / total_feedback_count
        
        # Calculate rating distribution
        rating_distribution = {i: 0 for i in range(1, 6)}
        for feedback in feedbacks:
            rating_distribution[feedback.rating] = rating_distribution.get(feedback.rating, 0) + 1
        
        # Extract keywords from comments
        all_comments = [f.comment for f in feedbacks if f.comment]
        keywords = self._extract_keywords(all_comments)
        
        # Get unique users who provided feedback
        unique_users = len(set(f.user_id for f in feedbacks))
        
        # Get total users who made purchases in the period
        total_purchases = db.query(Purchase).filter(
            and_(
                Purchase.purchase_date >= start_date,
                Purchase.purchase_date <= end_date
            )
        ).count()
        
        # Calculate feedback rate (simplified - assumes one purchase per user)
        feedback_rate = (unique_users / total_purchases * 100) if total_purchases > 0 else 0.0
        
        return AnalyticsReport(
            period_start=start_date,
            period_end=end_date,
            total_feedback_count=total_feedback_count,
            average_rating=round(average_rating, 2),
            rating_distribution=rating_distribution,
            most_frequent_keywords=keywords[:10],  # Top 10 keywords
            total_users=unique_users,
            feedback_rate=round(feedback_rate, 2)
        )
    
    def _extract_keywords(self, comments: List[str]) -> List[KeywordFrequency]:
        """
        Extract and count most frequent keywords from comments.
        
        Args:
            comments: List of comment strings
            
        Returns:
            List of KeywordFrequency objects sorted by count
        """
        # Common stop words to ignore
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should',
            'could', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'
        }
        
        # Extract words from all comments
        all_words = []
        for comment in comments:
            if comment:
                # Convert to lowercase and split by non-word characters
                words = re.findall(r'\b\w+\b', comment.lower())
                # Filter out stop words and short words
                words = [w for w in words if w not in stop_words and len(w) > 2]
                all_words.extend(words)
        
        # Count word frequencies
        word_counts = Counter(all_words)
        
        # Convert to KeywordFrequency objects and sort by count
        keywords = [
            KeywordFrequency(keyword=word, count=count)
            for word, count in word_counts.most_common()
        ]
        
        return keywords

