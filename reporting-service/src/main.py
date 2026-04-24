import os
import logging
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends, Response
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
import pandas as pd
from io import StringIO, BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/reportingdb")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database model
class Report(Base):
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    report_type = Column(String)  # 'pdf' or 'csv'
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Reporting Service")

class ReportRequest(BaseModel):
    name: str
    data: List[dict]
    format: str  # 'pdf' or 'csv'

class ReportResponse(BaseModel):
    id: int
    name: str
    report_type: str
    created_at: datetime
    
    class Config:
        orm_mode = True

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def generate_csv_report(data: List[dict]) -> str:
    """Generate CSV report content from data"""
    if not data:
        return ""
    
    df = pd.DataFrame(data)
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    return csv_buffer.getvalue()

def generate_pdf_report(name: str, data: List[dict]) -> bytes:
    """Generate PDF report content from data"""
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(1 * inch, height - 1 * inch, f"Compliance Report: {name}")
    
    # Date
    c.setFont("Helvetica", 12)
    c.drawString(1 * inch, height - 1.5 * inch, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Data table (simplified)
    y_position = height - 2 * inch
    if data:
        # Headers
        headers = list(data[0].keys())
        c.setFont("Helvetica-Bold", 10)
        for i, header in enumerate(headers):
            c.drawString(1 * inch + i * 1.5 * inch, y_position, str(header))
        
        # Data rows
        c.setFont("Helvetica", 10)
        for row in data[:20]:  # Limit to first 20 rows for simplicity
            y_position -= 0.3 * inch
            if y_position < 1 * inch:  # Create new page if needed
                c.showPage()
                y_position = height - 1 * inch
            
            for i, (key, value) in enumerate(row.items()):
                c.drawString(1 * inch + i * 1.5 * inch, y_position, str(value)[:30])  # Truncate long values
    
    c.save()
    buffer.seek(0)
    return buffer.getvalue()

@app.post("/reports", response_model=ReportResponse, status_code=201)
def create_report(report_request: ReportRequest, db: Session = Depends(get_db)):
    """Create a new compliance report in specified format"""
    try:
        if report_request.format.lower() == "csv":
            content = generate_csv_report(report_request.data)
        elif report_request.format.lower() == "pdf":
            content = generate_pdf_report(report_request.name, report_request.data).decode('latin1')  # Store as string for DB
        else:
            raise HTTPException(status_code=400, detail="Unsupported report format. Use 'pdf' or 'csv'.")
        
        report = Report(
            name=report_request.name,
            report_type=report_request.format.lower(),
            content=content
        )
        
        db.add(report)
        db.commit()
        db.refresh(report)
        
        logger.info(f"Created {report.report_type} report: {report.name}")
        return report
    except Exception as e:
        logger.error(f"Error creating report: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate report")

@app.get("/reports/{report_id}", response_class=Response)
def get_report(report_id: int, db: Session = Depends(get_db)):
    """Download a report by ID in its original format"""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    if report.report_type == "csv":
        return Response(
            content=report.content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={report.name}.csv"}
        )
    elif report.report_type == "pdf":
        # Convert stored string back to bytes
        pdf_bytes = report.content.encode('latin1')
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={report.name}.pdf"}
        )
    else:
        raise HTTPException(status_code=500, detail="Unsupported report format")

@app.get("/health")
def health_check():
    return {"status": "ok"}
