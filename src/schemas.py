"""
Pydantic models for API validation and data serialization
"""

from typing import Optional
from pydantic import BaseModel, Field


class LocationSchema(BaseModel):
    """Schema for defect location"""
    section: str = Field(..., description="Section name, e.g., 病程记录, 医嘱")
    field: Optional[str] = Field(None, description="Field name")
    line: Optional[int] = Field(None, description="Line number")
    record_id: Optional[str] = Field(None, description="Record identifier")


class DefectSchema(BaseModel):
    """Schema for a single defect"""
    id: str = Field(..., description="Unique defect identifier")
    type: str = Field(..., description="Defect type: missing_field, conflict, timeline_error, etc.")
    severity: str = Field(..., description="Severity: critical, major, minor, suggestion")
    location: LocationSchema
    description: str = Field(..., description="Defect description")
    suggestion: str = Field("", description="Correction suggestion")
    related_field: Optional[str] = Field(None, description="Related field name")


class RecordAnalysisSchema(BaseModel):
    """Schema for analyzed medical record result"""
    record_id: str = Field(..., description="Medical record identifier")
    patient_id: Optional[str] = Field(None, description="Patient identifier")
    defect_count: int = Field(0, description="Total number of defects found")
    critical_count: int = Field(0, description="Number of critical defects")
    major_count: int = Field(0, description="Number of major defects")
    defects: list[DefectSchema] = Field(default_factory=list, description="List of defects")


class BatchAnalysisSchema(BaseModel):
    """Schema for batch analysis results"""
    total_records: int = Field(..., description="Total number of records analyzed")
    records_with_defects: int = Field(0, description="Number of records containing defects")
    total_defects: int = Field(0, description="Total number of defects found")
    results: list[RecordAnalysisSchema] = Field(default_factory=list, description="Individual record results")