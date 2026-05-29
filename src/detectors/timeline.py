"""
Timeline Detector

Detects timeline errors in medical records, such as:
- Record created before patient admission
- Medication administered before prescribed
- Procedure performed after patient discharge
- Backdated entries

Following Chinese hospital customary format (时序台账).
"""

from datetime import datetime, timedelta
from typing import Optional
from ..models import Defect, DefectLocation, DefectType, Severity
from ..schemas import RecordAnalysisSchema


class TimelineDetector:
    """Detector for timeline errors in medical records."""

    def detect(self, record: RecordAnalysisSchema) -> list[Defect]:
        """
        Detect timeline errors in a medical record.

        Args:
            record: The medical record to check

        Returns:
            List of defects found
        """
        defects = []

        # Check for out-of-range dates
        defects.extend(self._check_date_ranges(record))

        # Check for sequence violations
        defects.extend(self._check_sequence(record))

        # Check for backdating
        defects.extend(self._check_backdating(record))

        return defects

    def _check_date_ranges(self, record: RecordAnalysisSchema) -> list[Defect]:
        """Check if dates are within valid ranges."""
        defects = []

        record_contents = getattr(self, "_record_contents", {})
        record_content = record_contents.get(record.record_id, {})

        if not record_content:
            return defects

        # Get patient timeline
        admission_date = getattr(self, "_admission_dates", {}).get(record.record_id)
        discharge_date = getattr(self, "_discharge_dates", {}).get(record.record_id)

        if not admission_date and not discharge_date:
            return defects

        # Check various date fields in the record
        date_fields_to_check = [
            ("病历首页", "入院日期"),
            ("病历首页", "出院日期"),
            ("病程记录", "记录日期"),
            ("医嘱单", "开嘱日期"),
            ("护理记录", "记录时间"),
        ]

        for section, field in date_fields_to_check:
            section_data = record_content.get(section, {})
            if isinstance(section_data, dict) and field in section_data:
                event_date = section_data[field]
                if isinstance(event_date, datetime):
                    defect = self.check_event_date(
                        record.record_id, event_date, section, field
                    )
                    if defect:
                        defects.append(defect)

        return defects

    def _check_sequence(self, record: RecordAnalysisSchema) -> list[Defect]:
        """Check if events occur in logical sequence."""
        defects = []

        record_contents = getattr(self, "_record_contents", {})
        record_content = record_contents.get(record.record_id, {})

        if not record_content:
            return defects

        # Get timeline dates
        admission_date = getattr(self, "_admission_dates", {}).get(record.record_id)
        discharge_date = getattr(self, "_discharge_dates", {}).get(record.record_id)

        if not admission_date or not discharge_date:
            return defects

        # Get key event dates
        home_admission = record_content.get("病历首页", {}).get("入院日期")
        home_discharge = record_content.get("病历首页", {}).get("出院日期")
        summary_admission = record_content.get("出院小结", {}).get("入院日期")
        summary_discharge = record_content.get("出院小结", {}).get("出院日期")

        # Check if discharge is before admission anywhere
        if home_admission and home_discharge and isinstance(home_admission, datetime) and isinstance(home_discharge, datetime):
            if home_discharge < home_admission:
                defects.append(Defect(
                    id=f"TL_SEQ_{record.record_id}_首页",
                    type=DefectType.TIMELINE_ERROR,
                    severity=Severity.CRITICAL,
                    location=DefectLocation(
                        section="病历首页",
                        field="出院日期",
                        record_id=record.record_id
                    ),
                    description="【时序错误】病历首页出院日期早于入院日期",
                    suggestion="请核实并修正日期",
                    related_field="入院日期"
                ))

        if summary_admission and summary_discharge and isinstance(summary_admission, datetime) and isinstance(summary_discharge, datetime):
            if summary_discharge < summary_admission:
                defects.append(Defect(
                    id=f"TL_SEQ_{record.record_id}_小结",
                    type=DefectType.TIMELINE_ERROR,
                    severity=Severity.CRITICAL,
                    location=DefectLocation(
                        section="出院小结",
                        field="出院日期",
                        record_id=record.record_id
                    ),
                    description="【时序错误】出院小结出院日期早于入院日期",
                    suggestion="请核实并修正日期",
                    related_field="入院日期"
                ))

        return defects

    def _check_backdating(self, record: RecordAnalysisSchema) -> list[Defect]:
        """Check for suspicious backdated entries."""
        defects = []

        record_contents = getattr(self, "_record_contents", {})
        record_content = record_contents.get(record.record_id, {})

        if not record_content:
            return defects

        # Check if record creation time is significantly after the recorded event time
        # This is a simplified check - real implementation would compare audit logs
        now = datetime.now()
        suspicious_threshold = timedelta(days=7)  # 7 days threshold for "suspicious"

        # Check key date fields against current time
        sections_to_check = ["病程记录", "医嘱单", "护理记录", "手术记录"]
        for section in sections_to_check:
            section_data = record_content.get(section, {})
            if isinstance(section_data, dict):
                date_field = "记录日期" if section == "病程记录" else "开嘱日期" if section == "医嘱单" else "记录时间"
                if date_field in section_data:
                    event_date = section_data[date_field]
                    if isinstance(event_date, datetime):
                        # If event date is significantly in the future or far in the past
                        if event_date > now or (now - event_date) > suspicious_threshold:
                            defects.append(Defect(
                                id=f"TL_BACK_{record.record_id}_{section}",
                                type=DefectType.TIMELINE_ERROR,
                                severity=Severity.MINOR,
                                location=DefectLocation(
                                    section=section,
                                    field=date_field,
                                    record_id=record.record_id
                                ),
                                description=f"【时序异常】{section}记录日期存在异常",
                                suggestion="请核实记录日期是否正确",
                                related_field=date_field
                            ))

        return defects

    def set_record_content(self, record_id: str, content: dict):
        """
        Set the actual record content for timeline checking.

        Args:
            record_id: Record identifier
            content: Dictionary mapping section/field to values
        """
        self._record_contents = getattr(self, "_record_contents", {})
        self._record_contents[record_id] = content

    def set_patient_admission_date(self, record_id: str, admission_date: datetime):
        """Set patient admission date for timeline reference."""
        self._admission_dates = getattr(self, "_admission_dates", {})
        self._admission_dates[record_id] = admission_date

    def set_patient_discharge_date(self, record_id: str, discharge_date: datetime):
        """Set patient discharge date for timeline reference."""
        self._discharge_dates = getattr(self, "_discharge_dates", {})
        self._discharge_dates[record_id] = discharge_date

    def check_event_date(self, record_id: str, event_date: datetime,
                         section: str, field: str) -> Optional[Defect]:
        """
        Check if an event date is within valid timeline.

        Returns:
            Defect if timeline error found, None otherwise
        """
        admission_date = getattr(self, "_admission_dates", {}).get(record_id)
        discharge_date = getattr(self, "_discharge_dates", {}).get(record_id)

        if admission_date and event_date < admission_date:
            return Defect(
                id=f"TL_before_admission_{record_id}_{section}_{field}",
                type=DefectType.TIMELINE_ERROR,
                severity=Severity.CRITICAL,
                location=DefectLocation(
                    section=section,
                    field=field,
                    record_id=record_id
                ),
                description=f"【{section}】{field}日期早于入院日期",
                suggestion="请核实并修正日期",
                related_field=field
            )

        if discharge_date and event_date > discharge_date:
            return Defect(
                id=f"TL_after_discharge_{record_id}_{section}_{field}",
                type=DefectType.TIMELINE_ERROR,
                severity=Severity.CRITICAL,
                location=DefectLocation(
                    section=section,
                    field=field,
                    record_id=record_id
                ),
                description=f"【{section}】{field}日期晚于出院日期",
                suggestion="请核实并修正日期",
                related_field=field
            )

        return None