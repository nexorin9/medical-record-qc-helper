"""
Missing Field Detector

Detects missing required fields in medical records.
Following Chinese hospital customary format and QC requirements.
"""

from typing import Optional
from ..models import Defect, DefectLocation, DefectType, Severity
from ..schemas import RecordAnalysisSchema


# Required fields by section (中医式台账习惯)
REQUIRED_FIELDS = {
    "病历首页": ["患者姓名", "性别", "年龄", "入院日期", "入院科室", "出院日期", "出院科室", "诊断"],
    "病程记录": ["记录日期", "记录医师", "主诉", "现病史", "查体", "处理", "签名"],
    "医嘱单": ["开嘱日期", "开嘱医师", "医嘱内容", "停止日期", "执行护士"],
    "护理记录": ["记录时间", "护理级别", "体温", "血压", "记录护士", "签名"],
    "手术记录": ["手术日期", "手术名称", "手术医师", "麻醉方式", "麻醉医师", "洗手护士", "巡回护士"],
    "出院小结": ["入院日期", "出院日期", "入院诊断", "出院诊断", "诊疗经过", "出院情况", "出院医嘱", "签名"],
}


class MissingFieldDetector:
    """Detector for missing required fields in medical records."""

    def detect(self, record: RecordAnalysisSchema) -> list[Defect]:
        """
        Detect missing required fields in a medical record.

        Args:
            record: The medical record to check

        Returns:
            List of defects found
        """
        defects = []
        section = record.record_id.split("_")[0] if record.record_id else "未知"

        # Check each section for missing fields
        for section_name, required_fields in REQUIRED_FIELDS.items():
            for field_name in required_fields:
                if not self._has_field(record, section_name, field_name):
                    defect = Defect(
                        id=f"MF_{record.record_id}_{section_name}_{field_name}",
                        type=DefectType.MISSING_FIELD,
                        severity=Severity.MAJOR,
                        location=DefectLocation(
                            section=section_name,
                            field=field_name,
                            record_id=record.record_id
                        ),
                        description=f"【{section_name}】缺少必填字段：{field_name}",
                        suggestion=f"请补充{field_name}信息",
                        related_field=field_name
                    )
                    defects.append(defect)

        return defects

    def _has_field(self, record: RecordAnalysisSchema, section: str, field: str) -> bool:
        """
        Check if a field exists in the record.
        Uses record content set via set_record_content(), otherwise checks record model fields.
        """
        # Check if we have actual record content stored
        record_contents = getattr(self, "_record_contents", {})
        record_content = record_contents.get(record.record_id, {})

        if record_content:
            # Use actual content if available
            section_content = record_content.get(section, {})
            if isinstance(section_content, dict):
                return field in section_content and section_content[field] is not None
            return False

        # Fallback: check if the field exists in the record's structured fields
        # For records parsed into a model, check relevant attributes
        if hasattr(record, "sections"):
            sections = getattr(record, "sections", {})
            if section in sections:
                section_data = sections[section]
                if isinstance(section_data, dict):
                    return field in section_data and section_data[field] is not None
        return False

    def set_record_content(self, record_id: str, content: dict):
        """
        Set the actual record content for field checking.

        Args:
            record_id: Record identifier
            content: Dictionary mapping section/field to values
        """
        self._record_contents = getattr(self, "_record_contents", {})
        self._record_contents[record_id] = content

    def check_field(self, record_id: str, section: str, field: str) -> bool:
        """Check if a specific field exists in the record content."""
        contents = getattr(self, "_record_contents", {})
        record_content = contents.get(record_id, {})
        section_content = record_content.get(section, {})
        return field in section_content and section_content[field] is not None