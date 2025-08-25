import pandas as pd
import pytz
from datetime import datetime, time, timedelta
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)

def load_data_to_db(db, csv_path, model_class):
    """Load CSV data into database"""
    try:
        df = pd.read_csv(csv_path)
        for _, row in df.iterrows():
            db_record = model_class(**row.to_dict())
            db.add(db_record)
        db.commit()
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        db.rollback()

def get_store_timezone(store_id: str, db) -> str:
    """Get timezone for a store, default to America/Chicago if not found"""
    timezone = db.query(StoreTimezone).filter(StoreTimezone.store_id == store_id).first()
    return timezone.timezone_str if timezone else "America/Chicago"

def get_business_hours(store_id: str, db) -> List[Tuple[int, time, time]]:
    """Get business hours for a store, return all days 00:00-23:59 if not found"""
    hours = db.query(BusinessHours).filter(BusinessHours.store_id == store_id).all()
    if not hours:
        # Return 24/7 if no business hours found
        return [(day, time(0, 0), time(23, 59, 59)) for day in range(7)]
    return [(h.day_of_week, h.start_time_local, h.end_time_local) for h in hours]

def is_within_business_hours(timestamp: datetime, business_hours: List[Tuple[int, time, time]], timezone_str: str) -> bool:
    """Check if a timestamp is within business hours"""
    try:
        store_tz = pytz.timezone(timezone_str)
        local_time = timestamp.astimezone(store_tz)
        day_of_week = local_time.weekday()
        current_time = local_time.time()
        
        for day, start_time, end_time in business_hours:
            if day == day_of_week:
                return start_time <= current_time <= end_time
        return False
    except Exception as e:
        logger.error(f"Error checking business hours: {e}")
        return False

def calculate_uptime_downtime(store_id: str, db, current_time: datetime) -> dict:
    """Calculate uptime and downtime for a store"""
    # Get store timezone and business hours
    timezone_str = get_store_timezone(store_id, db)
    business_hours = get_business_hours(store_id, db)
    
    # Get all status records for the store
    status_records = db.query(StoreStatus).filter(
        StoreStatus.store_id == store_id
    ).order_by(StoreStatus.timestamp_utc).all()
    
    if not status_records:
        return {
            "uptime_last_hour": 0,
            "uptime_last_day": 0,
            "uptime_last_week": 0,
            "downtime_last_hour": 0,
            "downtime_last_day": 0,
            "downtime_last_week": 0
        }
    
    # Calculate time intervals
    one_hour_ago = current_time - timedelta(hours=1)
    one_day_ago = current_time - timedelta(days=1)
    one_week_ago = current_time - timedelta(weeks=1)
    
    # Initialize counters
    uptime_last_hour = 0
    uptime_last_day = 0
    uptime_last_week = 0
    
    downtime_last_hour = 0
    downtime_last_day = 0
    downtime_last_week = 0
    
    # Filter records by time period and business hours
    for i in range(len(status_records) - 1):
        current_record = status_records[i]
        next_record = status_records[i + 1]
        
        # Skip if not within business hours
        if not is_within_business_hours(current_record.timestamp_utc, business_hours, timezone_str):
            continue
        
        # Calculate duration between polls
        duration = (next_record.timestamp_utc - current_record.timestamp_utc).total_seconds() / 60  # in minutes
        
        # Determine status
        if current_record.status == "active":
            # Add to appropriate time periods
            if current_record.timestamp_utc >= one_hour_ago:
                uptime_last_hour += duration
            if current_record.timestamp_utc >= one_day_ago:
                uptime_last_day += duration
            if current_record.timestamp_utc >= one_week_ago:
                uptime_last_week += duration
        else:
            if current_record.timestamp_utc >= one_hour_ago:
                downtime_last_hour += duration
            if current_record.timestamp_utc >= one_day_ago:
                downtime_last_day += duration
            if current_record.timestamp_utc >= one_week_ago:
                downtime_last_week += duration
    
    # Convert to required units
    return {
        "uptime_last_hour": uptime_last_hour,
        "uptime_last_day": uptime_last_day / 60,  # convert to hours
        "uptime_last_week": uptime_last_week / 60,  # convert to hours
        "downtime_last_hour": downtime_last_hour,
        "downtime_last_day": downtime_last_day / 60,  # convert to hours
        "downtime_last_week": downtime_last_week / 60  # convert to hours
    }