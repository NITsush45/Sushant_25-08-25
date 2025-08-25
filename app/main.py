from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import pandas as pd
import tempfile
import os

from .database import get_db
from .schemas import ReportResponse, ReportStatus
from .report_generator import ReportGenerator
from .models import Base, StoreStatus, BusinessHours, StoreTimezone

app = FastAPI(title="Store Monitoring System")

# Initialize database
@app.on_event("startup")
def startup_event():
    db = next(get_db())
    Base.metadata.create_all(bind=db.bind)
    
    # Load data from CSV files (in a real app, this would be done separately)
    try:
        from .utils import load_data_to_db
        # Load data from CSV files if they exist
        if os.path.exists("data/store_status.csv"):
            load_data_to_db(db, "data/store_status.csv", StoreStatus)
        if os.path.exists("data/menu_hours.csv"):
            load_data_to_db(db, "data/menu_hours.csv", BusinessHours)
        if os.path.exists("data/store_timezone.csv"):
            load_data_to_db(db, "data/store_timezone.csv", StoreTimezone)
    except Exception as e:
        print(f"Error loading data: {e}")

@app.post("/trigger_report", response_model=ReportResponse)
def trigger_report(db: Session = Depends(get_db)):
    generator = ReportGenerator(db)
    report_id = generator.trigger_report()
    return ReportResponse(report_id=report_id)

@app.get("/get_report/{report_id}", response_model=ReportStatus)
def get_report(report_id: str, db: Session = Depends(get_db)):
    generator = ReportGenerator(db)
    report = generator.get_report_status(report_id)
    
    if report["status"] == "Not Found":
        raise HTTPException(status_code=404, detail="Report not found")
    
    if report["status"] != "Complete":
        return ReportStatus(status="Running")
    
    # Create a temporary CSV file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        csv_data = generator.get_report_csv(report_id)
        f.write(csv_data)
        temp_file_path = f.name
    
    return FileResponse(
        temp_file_path,
        media_type="text/csv",
        filename=f"report_{report_id}.csv"
    )

@app.get("/")
def read_root():
    return {"message": "Store Monitoring System API"}