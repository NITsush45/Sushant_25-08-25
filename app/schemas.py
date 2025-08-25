from pydantic import BaseModel
from typing import Optional
import datetime

class ReportRequest(BaseModel):
    pass

class ReportResponse(BaseModel):
    report_id: str

class ReportStatus(BaseModel):
    status: str
    data: Optional[list] = None

class StoreReport(BaseModel):
    store_id: str
    uptime_last_hour: float
    uptime_last_day: float
    uptime_last_week: float
    downtime_last_hour: float
    downtime_last_day: float
    downtime_last_week: float