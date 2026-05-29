"""
Tests for rule engine and detectors.
"""

import pytest
from src.models import DefectType, Severity, DefectLocation, Defect
from src.rules import RuleEngine
from src.schemas import RecordAnalysisSchema, LocationSchema


class TestRuleEngine:
    """Tests for RuleEngine."""

    def test_rule_engine_init(self):
        """Test rule engine initialization."""
        engine = RuleEngine()
        assert engine.missing_field_detector is not None
        assert engine.conflict_detector is not None
        assert engine.timeline_detector is not None

    def test_detect_returns_summary(self):
        """Test that detect returns a RecordDefectSummary."""
        engine = RuleEngine()
        record = RecordAnalysisSchema(
            record_id="test_001",
            patient_id="P001"
        )
        summary = engine.detect(record)
        assert summary.record_id == "test_001"
        assert summary.patient_id == "P001"

    def test_set_record_content(self):
        """Test setting record content for detectors."""
        engine = RuleEngine()
        content = {
            "病历首页": {
                "患者姓名": "张三",
                "性别": "男"
            }
        }
        engine.set_record_content("test_001", content)

        # Verify content was set
        assert engine.missing_field_detector._record_contents.get("test_001") == content


class TestMissingFieldDetector:
    """Tests for MissingFieldDetector."""

    def test_detector_init(self):
        """Test detector initialization."""
        from src.detectors import MissingFieldDetector
        detector = MissingFieldDetector()
        assert detector is not None

    def test_required_fields_defined(self):
        """Test that required fields are properly defined."""
        from src.detectors.missing_field import REQUIRED_FIELDS
        assert "病历首页" in REQUIRED_FIELDS
        assert "患者姓名" in REQUIRED_FIELDS["病历首页"]


class TestConflictDetector:
    """Tests for ConflictDetector."""

    def test_detector_init(self):
        """Test detector initialization."""
        from src.detectors import ConflictDetector
        detector = ConflictDetector()
        assert detector is not None

    def test_compare_field_returns_none_when_not_found(self):
        """Test compare_field returns None when fields not found."""
        from src.detectors import ConflictDetector
        detector = ConflictDetector()
        result = detector.compare_field("nonexistent", "section1", "field1",
                                        "section2", "field2")
        assert result is None


class TestTimelineDetector:
    """Tests for TimelineDetector."""

    def test_detector_init(self):
        """Test detector initialization."""
        from src.detectors import TimelineDetector
        detector = TimelineDetector()
        assert detector is not None

    def test_set_admission_date(self):
        """Test setting patient admission date."""
        from src.detectors import TimelineDetector
        from datetime import datetime
        detector = TimelineDetector()
        admission = datetime(2024, 1, 1)
        detector.set_patient_admission_date("test_001", admission)
        assert detector._admission_dates.get("test_001") == admission


if __name__ == "__main__":
    pytest.main([__file__, "-v"])