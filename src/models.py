"""
Medical Record Defect Data Models
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class DefectType(str, Enum):
    """Defect type enumeration"""
    MISSING_FIELD = "missing_field"
    CONFLICT = "conflict"
    TIMELINE_ERROR = "timeline_error"
    FORMAT_ERROR = "format_error"
    LOGIC_ERROR = "logic_error"


class Severity(str, Enum):
    """Defect severity level"""
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    SUGGESTION = "suggestion"


@dataclass
class DefectLocation:
    """Location information of a defect in the medical record"""
    section: str  # e.g., "病程记录", "医嘱", "护理记录"
    field: Optional[str] = None  # e.g., "体温", "血压"
    line: Optional[int] = None
    record_id: Optional[str] = None


@dataclass
class Defect:
    """Medical record defect entity"""
    id: str
    type: DefectType
    severity: Severity
    location: DefectLocation
    description: str
    suggestion: str = ""
    related_field: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type.value,
            "severity": self.severity.value,
            "location": {
                "section": self.location.section,
                "field": self.location.field,
                "line": self.location.line,
                "record_id": self.location.record_id,
            },
            "description": self.description,
            "suggestion": self.suggestion,
            "related_field": self.related_field,
        }


@dataclass
class RecordDefectSummary:
    """Summary of defects found in a single medical record"""
    record_id: str
    patient_id: Optional[str] = None
    defects: list[Defect] = field(default_factory=list)

    def add_defect(self, defect: Defect):
        self.defects.append(defect)

    @property
    def critical_count(self) -> int:
        return sum(1 for d in self.defects if d.severity == Severity.CRITICAL)

    @property
    def major_count(self) -> int:
        return sum(1 for d in self.defects if d.severity == Severity.MAJOR)

    @property
    def total_count(self) -> int:
        return len(self.defects)

    def to_dict(self) -> dict:
        return {
            "record_id": self.record_id,
            "patient_id": self.patient_id,
            "defect_count": self.total_count,
            "critical_count": self.critical_count,
            "major_count": self.major_count,
            "defects": [d.to_dict() for d in self.defects],
        }