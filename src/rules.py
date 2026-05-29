"""
Rule Engine for Medical Record Defect Detection

Orchestrates all detectors and provides unified interface for defect detection.
Following Chinese hospital customary workflow (台账式质控).
"""

from typing import Optional
from .models import Defect, RecordDefectSummary
from .schemas import RecordAnalysisSchema
from .detectors import MissingFieldDetector, ConflictDetector, TimelineDetector


class RuleEngine:
    """
    Rule-based medical record defect detection engine.

    Coordinates multiple detectors:
    - MissingFieldDetector: detects missing required fields
    - ConflictDetector: detects conflicting information
    - TimelineDetector: detects timeline errors
    """

    def __init__(self):
        """Initialize the rule engine with all detectors."""
        self.missing_field_detector = MissingFieldDetector()
        self.conflict_detector = ConflictDetector()
        self.timeline_detector = TimelineDetector()

    def detect(self, record: RecordAnalysisSchema) -> RecordDefectSummary:
        """
        Run all detectors on a medical record.

        Args:
            record: The medical record to check

        Returns:
            Summary of all defects found
        """
        summary = RecordDefectSummary(
            record_id=record.record_id,
            patient_id=record.patient_id
        )

        # Run all detectors
        all_defects: list[Defect] = []

        # Missing field detection
        mf_defects = self.missing_field_detector.detect(record)
        all_defects.extend(mf_defects)

        # Conflict detection
        conflict_defects = self.conflict_detector.detect(record)
        all_defects.extend(conflict_defects)

        # Timeline detection
        timeline_defects = self.timeline_detector.detect(record)
        all_defects.extend(timeline_defects)

        # Add all defects to summary
        for defect in all_defects:
            summary.add_defect(defect)

        return summary

    def set_record_content(self, record_id: str, content: dict):
        """
        Set record content for all detectors.

        Args:
            record_id: Record identifier
            content: Dictionary mapping section/field to values
        """
        self.missing_field_detector.set_record_content(record_id, content)
        self.conflict_detector.set_record_content(record_id, content)
        self.timeline_detector.set_record_content(record_id, content)

    def set_patient_timeline(self, record_id: str, admission_date=None,
                              discharge_date=None):
        """
        Set patient timeline for timeline detector reference.

        Args:
            record_id: Record identifier
            admission_date: Patient admission datetime
            discharge_date: Patient discharge datetime
        """
        if admission_date:
            self.timeline_detector.set_patient_admission_date(record_id, admission_date)
        if discharge_date:
            self.timeline_detector.set_patient_discharge_date(record_id, discharge_date)

    def add_custom_rule(self, rule_name: str, rule_func: callable):
        """
        Add a custom detection rule.

        Args:
            rule_name: Name of the rule
            rule_func: Function that takes record and returns list of defects
        """
        if not hasattr(self, "_custom_rules"):
            self._custom_rules = {}
        self._custom_rules[rule_name] = rule_func

    def run_custom_rules(self, record: RecordAnalysisSchema) -> list[Defect]:
        """Run all custom rules on a record."""
        defects = []
        if hasattr(self, "_custom_rules"):
            for rule_func in self._custom_rules.values():
                defects.extend(rule_func(record))
        return defects