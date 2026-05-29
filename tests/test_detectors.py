"""
Tests for detectors.
"""

import pytest
from datetime import datetime
from src.detectors import MissingFieldDetector, ConflictDetector, TimelineDetector
from src.schemas import RecordAnalysisSchema


class TestMissingFieldDetector:
    """Tests for MissingFieldDetector."""

    def test_detect_returns_list(self):
        """Test that detect returns a list."""
        detector = MissingFieldDetector()
        record = RecordAnalysisSchema(record_id="test_001")
        defects = detector.detect(record)
        assert isinstance(defects, list)

    def test_set_record_content(self):
        """Test setting record content."""
        detector = MissingFieldDetector()
        content = {"病历首页": {"患者姓名": "张三"}}
        detector.set_record_content("test_001", content)
        assert detector._record_contents["test_001"] == content

    def test_check_field(self):
        """Test checking if field exists."""
        detector = MissingFieldDetector()
        content = {"病历首页": {"患者姓名": "张三"}}
        detector.set_record_content("test_001", content)
        assert detector.check_field("test_001", "病历首页", "患者姓名") is True
        assert detector.check_field("test_001", "病历首页", "不存在字段") is False


class TestConflictDetector:
    """Tests for ConflictDetector."""

    def test_detect_returns_list(self):
        """Test that detect returns a list."""
        detector = ConflictDetector()
        record = RecordAnalysisSchema(record_id="test_001")
        defects = detector.detect(record)
        assert isinstance(defects, list)

    def test_compare_field_match(self):
        """Test comparing fields that match."""
        detector = ConflictDetector()
        content = {
            "病历首页": {"诊断": "肺炎"},
            "出院小结": {"出院诊断": "肺炎"}
        }
        detector.set_record_content("test_001", content)
        result = detector.compare_field("test_001", "病历首页", "诊断",
                                        "出院小结", "出院诊断")
        assert result is True

    def test_compare_field_conflict(self):
        """Test comparing fields that conflict."""
        detector = ConflictDetector()
        content = {
            "病历首页": {"诊断": "肺炎"},
            "出院小结": {"出院诊断": "胃炎"}
        }
        detector.set_record_content("test_001", content)
        result = detector.compare_field("test_001", "病历首页", "诊断",
                                        "出院小结", "出院诊断")
        assert result is False


class TestTimelineDetector:
    """Tests for TimelineDetector."""

    def test_detect_returns_list(self):
        """Test that detect returns a list."""
        detector = TimelineDetector()
        record = RecordAnalysisSchema(record_id="test_001")
        defects = detector.detect(record)
        assert isinstance(defects, list)

    def test_set_patient_timeline(self):
        """Test setting patient timeline."""
        detector = TimelineDetector()
        admission = datetime(2024, 1, 1)
        discharge = datetime(2024, 1, 10)
        detector.set_patient_admission_date("test_001", admission)
        detector.set_patient_discharge_date("test_001", discharge)
        assert detector._admission_dates["test_001"] == admission
        assert detector._discharge_dates["test_001"] == discharge

    def test_check_event_date_valid(self):
        """Test checking event date within timeline."""
        detector = TimelineDetector()
        admission = datetime(2024, 1, 1)
        discharge = datetime(2024, 1, 10)
        detector.set_patient_admission_date("test_001", admission)
        detector.set_patient_discharge_date("test_001", discharge)

        event_date = datetime(2024, 1, 5)
        defect = detector.check_event_date("test_001", event_date, "病程记录", "记录日期")
        assert defect is None  # No defect

    def test_check_event_date_before_admission(self):
        """Test checking event date before admission."""
        detector = TimelineDetector()
        admission = datetime(2024, 1, 5)
        discharge = datetime(2024, 1, 10)
        detector.set_patient_admission_date("test_001", admission)
        detector.set_patient_discharge_date("test_001", discharge)

        event_date = datetime(2024, 1, 1)
        defect = detector.check_event_date("test_001", event_date, "病程记录", "记录日期")
        assert defect is not None
        assert "早于入院日期" in defect.description


if __name__ == "__main__":
    pytest.main([__file__, "-v"])