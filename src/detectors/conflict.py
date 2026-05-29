"""
Conflict Detector

Detects conflicting information within medical records.
For example: diagnosis contradicts medication, or timeline inconsistencies.
Following Chinese hospital customary format (台账式对账).
"""

from typing import Optional
from ..models import Defect, DefectLocation, DefectType, Severity
from ..schemas import RecordAnalysisSchema


# Conflict rules: section pairs that should be consistent
CONFLICT_RULES = {
    ("病历首页", "诊断"): [
        ("出院小结", "出院诊断"),
    ],
    ("医嘱单", "药品"): [
        ("护理记录", "用药记录"),
    ],
    ("病程记录", "主诉"): [
        ("病历首页", "主诉"),
    ],
}


class ConflictDetector:
    """Detector for conflicting information in medical records."""

    def detect(self, record: RecordAnalysisSchema) -> list[Defect]:
        """
        Detect conflicting information in a medical record.

        Args:
            record: The medical record to check

        Returns:
            List of defects found
        """
        defects = []

        # Check diagnosis-consistency conflicts
        defects.extend(self._check_diagnosis_conflicts(record))

        # Check medication conflicts
        defects.extend(self._check_medication_conflicts(record))

        # Check timeline conflicts
        defects.extend(self._check_info_consistency(record))

        return defects

    def _check_diagnosis_conflicts(self, record: RecordAnalysisSchema) -> list[Defect]:
        """Check if admission and discharge diagnoses are consistent."""
        defects = []

        # Get record content
        record_contents = getattr(self, "_record_contents", {})
        record_content = record_contents.get(record.record_id, {})

        if not record_content:
            return defects

        # Check for diagnosis conflicts between 病历首页 and 出院小结
        home_diagnosis = record_content.get("病历首页", {}).get("诊断")
        summary_diagnosis = record_content.get("出院小结", {}).get("出院诊断")

        if home_diagnosis and summary_diagnosis:
            # If diagnoses exist in both places, they should be consistent
            # A simple check: if both mention the same disease category, it's consistent
            # This is a placeholder - real implementation would use medical NLP
            if not self._diagnoses_consistent(str(home_diagnosis), str(summary_diagnosis)):
                defects.append(Defect(
                    id=f"CF_DIAG_{record.record_id}",
                    type=DefectType.CONFLICT,
                    severity=Severity.MAJOR,
                    location=DefectLocation(
                        section="病历首页",
                        field="诊断",
                        record_id=record.record_id
                    ),
                    description=f"【诊断不一致】病历首页诊断与出院小结诊断存在差异",
                    suggestion="请核实并修正诊断信息",
                    related_field="出院诊断"
                ))

        return defects

    def _diagnoses_consistent(self, diag1: str, diag2: str) -> bool:
        """Check if two diagnosis strings are consistent."""
        # Simple implementation: check if key disease terms overlap
        # Real implementation would use medical NLP/knowledge graph
        import re
        # Extract alphanumeric terms
        terms1 = set(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', diag1))
        terms2 = set(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', diag2))
        # Remove common stop words
        stop_words = {"和", "或", "及", "与", "的", "为", "等", "症", "病", "性", "型"}
        terms1 -= stop_words
        terms2 -= stop_words
        # If they share significant terms, consider consistent
        overlap = terms1 & terms2
        return len(overlap) >= min(2, len(terms1), len(terms2))

    def _check_medication_conflicts(self, record: RecordAnalysisSchema) -> list[Defect]:
        """Check if medication orders match nursing administration records."""
        defects = []

        record_contents = getattr(self, "_record_contents", {})
        record_content = record_contents.get(record.record_id, {})

        if not record_content:
            return defects

        # Get medication data from 医嘱单 and 护理记录
        order_drugs = record_content.get("医嘱单", {}).get("药品", [])
        nursing_drugs = record_content.get("护理记录", {}).get("用药记录", [])

        if not order_drugs or not nursing_drugs:
            return defects

        # Check if each nursing administration has a corresponding order
        for nursing_drug in nursing_drugs:
            if isinstance(nursing_drug, dict) and "药品名称" in nursing_drug:
                drug_name = nursing_drug["药品名称"]
                if drug_name not in str(order_drugs):
                    defects.append(Defect(
                        id=f"CF_MED_{record.record_id}_{drug_name}",
                        type=DefectType.CONFLICT,
                        severity=Severity.MAJOR,
                        location=DefectLocation(
                            section="护理记录",
                            field="用药记录",
                            record_id=record.record_id
                        ),
                        description=f"【用药冲突】护理记录中的药品{drug_name}无对应医嘱",
                        suggestion="请核实药品使用情况",
                        related_field="医嘱单"
                    ))

        return defects

    def _check_info_consistency(self, record: RecordAnalysisSchema) -> list[Defect]:
        """Check if information across sections is consistent."""
        defects = []
        # Placeholder for real conflict detection logic
        return defects

    def set_record_content(self, record_id: str, content: dict):
        """
        Set the actual record content for conflict checking.

        Args:
            record_id: Record identifier
            content: Dictionary mapping section/field to values
        """
        self._record_contents = getattr(self, "_record_contents", {})
        self._record_contents[record_id] = content

    def compare_field(self, record_id: str, section1: str, field1: str,
                      section2: str, field2: str) -> Optional[bool]:
        """
        Compare two field values for consistency.

        Returns:
            True if values match, False if they conflict, None if fields not found
        """
        contents = getattr(self, "_record_contents", {})
        record_content = contents.get(record_id, {})

        value1 = record_content.get(section1, {}).get(field1)
        value2 = record_content.get(section2, {}).get(field2)

        if value1 is None or value2 is None:
            return None

        return value1 == value2