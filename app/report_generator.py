import uuid
import pandas as pd
from typing import List, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from .models import StoreStatus, BusinessHours, StoreTimezone
from .utils import calculate_uptime_downtime
import logging

logger = logging.getLogger(__name__)

class ReportGenerator:
    def __init__(self, db: Session):
        self.db = db
        self.reports = {}  # In production, use a proper database for this
    
    def generate_report_id(self) -> str:
        return str(uuid.uuid4())
    
    def trigger_report(self) -> str:
        report_id = self.generate_report_id()
        self.reports[report_id] = {"status": "Running", "data": None}
        
        # In a real application, this would be done in a background task
        # For simplicity, we'll do it synchronously here
        try:
            report_data = self.generate_report_data()
            self.reports[report_id] = {"status": "Complete", "data": report_data}
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            self.reports[report_id] = {"status": "Failed", "data": None}
        
        return report_id
    
    def generate_report_data(self) -> List[Dict]:
        # Get current time (max timestamp from store_status)
        current_time = self.db.query(StoreStatus.timestamp_utc).order_by(
            StoreStatus.timestamp_utc.desc()
        ).first()[0]
        
        # Get all store IDs
        store_ids = [id[0] for id in self.db.query(StoreStatus.store_id).distinct().all()]
        
        report_data = []
        for store_id in store_ids:
            try:
                metrics = calculate_uptime_downtime(store_id, self.db, current_time)
                report_data.append({
                    "store_id": store_id,
                    **metrics
                })
            except Exception as e:
                logger.error(f"Error processing store {store_id}: {e}")
                continue
        
        return report_data
    
    def get_report_status(self, report_id: str) -> Dict:
        return self.reports.get(report_id, {"status": "Not Found", "data": None})
    
    def get_report_csv(self, report_id: str) -> str:
        report = self.reports.get(report_id)
        if not report or report["status"] != "Complete":
            return None
        
        df = pd.DataFrame(report["data"])
        return df.to_csv(index=False)