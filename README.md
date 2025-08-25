Store Monitoring System
A FastAPI-based system for monitoring restaurant online status and generating comprehensive reports on uptime and downtime during business hours.

Features
RESTful API Endpoints: Trigger and retrieve reports via API calls

CSV Data Ingestion: Automatically loads and processes store data from CSV files

Timezone Handling: Properly handles timezone conversions for accurate reporting

Business Hours Calculation: Only considers uptime/downtime during business hours

Report Generation: Creates detailed CSV reports with store metrics

Docker Support: Containerized deployment for easy setup

Technology Stack
Backend Framework: FastAPI

Database: SQLite (with PostgreSQL support ready)

Data Processing: Pandas, NumPy

Timezone Handling: pytz

Containerization: Docker, Docker Compose

Testing: Pytest (test suite included)

Installation
Prerequisites
Python 3.9 or higher

pip (Python package manager)

(Optional) Docker and Docker Compose

Local Installation
Clone or download the project files

Navigate to the project directory

Install dependencies:

bash
pip install -r requirements.txt
Download the data files from this link

Extract and place the CSV files in the data/ directory:

store_status.csv

menu_hours.csv

store_timezone.csv

Run the application:

bash
uvicorn app.main:app --reload
Docker Installation
Ensure Docker and Docker Compose are installed

Run:

bash
docker-compose up --build
Usage
API Endpoints
Trigger Report Generation

text
POST /trigger_report
Returns a unique report ID for tracking

Get Report Status/Download

text
GET /get_report/{report_id}
Returns "Running" if report is being generated, or the CSV file when complete

API Documentation

text
GET /docs
Interactive API documentation (Swagger UI)

Example Usage
Trigger a report:

bash
curl -X POST "http://localhost:8000/trigger_report"
Response: {"report_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"}

Check report status:

bash
curl "http://localhost:8000/get_report/a1b2c3d4-e5f6-7890-abcd-ef1234567890"
Project Structure
text
store_monitoring/
├── app/                 # Main application code
│   ├── __init__.py     # Package initialization
│   ├── main.py         # FastAPI application and routes
│   ├── models.py       # Database models
│   ├── database.py     # Database configuration
│   ├── schemas.py      # Pydantic schemas
│   ├── utils.py        # Utility functions
│   ├── report_generator.py # Report generation logic
│   └── config.py       # Application configuration
├── data/               # CSV data files
├── tests/              # Test suite
├── requirements.txt    # Python dependencies
├── Dockerfile         # Docker configuration
├── docker-compose.yml # Docker compose setup
└── README.md          # This file
Data Sources
The system processes three CSV files:

store_status.csv: Hourly polling data with columns:

store_id, timestamp_utc, status (active/inactive)

menu_hours.csv: Business hours with columns:

store_id, dayOfWeek (0=Monday, 6=Sunday), start_time_local, end_time_local

store_timezone.csv: Store timezones with columns:

store_id, timezone_str

Report Output
The generated CSV report contains the following columns:

store_id: Unique identifier for each store

uptime_last_hour: Uptime in minutes for the last hour

uptime_last_day: Uptime in hours for the last day

uptime_last_week: Uptime in hours for the last week

downtime_last_hour: Downtime in minutes for the last hour

downtime_last_day: Downtime in hours for the last day

downtime_last_week: Downtime in hours for the last week

Key Features
Business Hours Consideration: Only considers time during business hours for uptime/downtime calculations

Timezone Handling: Properly converts UTC timestamps to local time for accurate reporting

Data Interpolation: Fills gaps between polls using logical interpolation

Fallback Values: Uses sensible defaults for missing timezone or business hours data

Error Handling: Comprehensive error handling for data processing and API calls

Assumptions and Considerations
If business hours data is missing for a store, it's assumed to be open 24/7

If timezone data is missing, "America/Chicago" is used as default

The current time for report generation is set to the maximum timestamp in the store_status data

Time between polls is used to interpolate uptime/downtime for the entire interval

Improvements and Future Work
Background Processing: Implement Celery or similar for asynchronous report generation

Database Optimization: Use PostgreSQL for production with proper indexing

Caching: Implement Redis for caching frequently accessed data

Authentication: Add JWT-based authentication for API endpoints

Frontend Interface: Create a React/Vue.js frontend for better user experience

Real-time Updates: Implement WebSocket support for real-time report status updates

Data Validation: Add comprehensive validation for CSV uploads

Rate Limiting: Implement rate limiting on API endpoints

Monitoring: Add Prometheus/Grafana for application monitoring

Logging: Implement structured logging for better debugging

Sample Output
A sample CSV output is available in the data/sample_report.csv file or can be generated by running the application and triggering a report.

License
This project is created as part of a technical assessment.