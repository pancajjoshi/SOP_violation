from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class ReportFormat(str, Enum):
    PDF = "pdf"
    CSV = "csv"
    XLSX = "xlsx"
    JSON = "json"

class ReportSectionType(str, Enum):
    SUMMARY = "summary"
    VIOLATIONS = "violations"
    RULES = "rules"
    AUDIT_LOG = "audit_log"
    CUSTOM = "custom"

class ReportFilter(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    severity_levels: Optional[List[int]] = None
    rule_ids: Optional[List[str]] = None
    file_ids: Optional[List[str]] = None
    tags: Optional[List[str]] = None

class ReportSection(BaseModel):
    type: ReportSectionType
    title: str
    description: Optional[str] = None
    data_source: str  # e.g., "violations", "rules", "audit"
    filters: Optional[ReportFilter] = None
    display_options: Optional[Dict[str, Any]] = None

class ReportConfiguration(BaseModel):
    name: str = Field(..., description="Name of the report")
    description: Optional[str] = Field(None, description="Description of the report")
    format: ReportFormat = Field(..., description="Export format for the report")
    sections: List[ReportSection] = Field(..., description="Sections to include in the report")
    filters: ReportFilter = Field(..., description="Global filters to apply")
    timezone: str = Field("UTC", description="Timezone for date/time fields")
    include_metadata: bool = Field