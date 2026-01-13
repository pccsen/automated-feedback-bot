"""
Admin router for configuration and analytics endpoints.
"""
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.analytics import AnalyticsReport
from app.schemas.admin import ConfigUpdate, ConfigResponse
from app.services.analytics import AnalyticsService
from app.config import settings
from datetime import datetime, timedelta
import json
import csv
import io

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/report", response_model=AnalyticsReport)
def get_weekly_report(
    start_date: datetime = Query(None, description="Start date of report period"),
    end_date: datetime = Query(None, description="End date of report period"),
    format: str = Query("json", regex="^(json|csv)$", description="Output format"),
    db: Session = Depends(get_db)
):
    """
    Get weekly aggregated analytics report.
    
    Returns:
    - Total feedback count
    - Average rating
    - Rating distribution
    - Most frequent keywords in comments
    - Total users and feedback rate
    """
    analytics_service = AnalyticsService()
    report = analytics_service.generate_weekly_report(db, start_date, end_date)
    
    if format == "csv":
        # Generate CSV response
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Period Start", report.period_start.isoformat()])
        writer.writerow(["Period End", report.period_end.isoformat()])
        writer.writerow(["Total Feedback Count", report.total_feedback_count])
        writer.writerow(["Average Rating", report.average_rating])
        writer.writerow(["Total Users", report.total_users])
        writer.writerow(["Feedback Rate (%)", report.feedback_rate])
        
        # Rating distribution
        writer.writerow([])
        writer.writerow(["Rating", "Count"])
        for rating, count in sorted(report.rating_distribution.items()):
            writer.writerow([rating, count])
        
        # Keywords
        writer.writerow([])
        writer.writerow(["Keyword", "Count"])
        for kw in report.most_frequent_keywords:
            writer.writerow([kw.keyword, kw.count])
        
        csv_content = output.getvalue()
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=analytics_report.csv"}
        )
    else:
        # JSON response (default)
        return report


@router.get("/config", response_model=ConfigResponse)
def get_config():
    """
    Get current configuration settings.
    """
    return ConfigResponse(
        feedback_interval_m=settings.FEEDBACK_INTERVAL_M,
        feedback_interval_n=settings.FEEDBACK_INTERVAL_N,
        feedback_interval_k=settings.FEEDBACK_INTERVAL_K,
        rating_message_template=settings.RATING_MESSAGE_TEMPLATE,
        comment_message_template=settings.COMMENT_MESSAGE_TEMPLATE
    )


@router.patch("/config", response_model=ConfigResponse)
def update_config(
    config_update: ConfigUpdate
):
    """
    Update configuration settings.
    
    Note: In a production system, these should be stored in a database
    and reloaded dynamically. For MVP, we update the settings object.
    """
    if config_update.feedback_interval_m is not None:
        settings.FEEDBACK_INTERVAL_M = config_update.feedback_interval_m
    if config_update.feedback_interval_n is not None:
        settings.FEEDBACK_INTERVAL_N = config_update.feedback_interval_n
    if config_update.feedback_interval_k is not None:
        settings.FEEDBACK_INTERVAL_K = config_update.feedback_interval_k
    if config_update.rating_message_template is not None:
        settings.RATING_MESSAGE_TEMPLATE = config_update.rating_message_template
    if config_update.comment_message_template is not None:
        settings.COMMENT_MESSAGE_TEMPLATE = config_update.comment_message_template
    
    return ConfigResponse(
        feedback_interval_m=settings.FEEDBACK_INTERVAL_M,
        feedback_interval_n=settings.FEEDBACK_INTERVAL_N,
        feedback_interval_k=settings.FEEDBACK_INTERVAL_K,
        rating_message_template=settings.RATING_MESSAGE_TEMPLATE,
        comment_message_template=settings.COMMENT_MESSAGE_TEMPLATE
    )

