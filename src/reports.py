"""
Report Generator Module

Generates correction lists in hospital customary format.
Supports Excel, JSON, and text export.
Following Chinese hospital customary workflow (台账式整改清单).
"""

import json
from pathlib import Path
from typing import Optional

from .exporters.excel import ExcelExporter
from .exporters.json import JsonExporter


class ReportGenerator:
    """Generator for medical record defect reports."""

    def __init__(self):
        """Initialize report generator with exporters."""
        self.excel_exporter = ExcelExporter()
        self.json_exporter = JsonExporter()

    def export_excel(self, data: dict, output_path: Path):
        """
        Export report to Excel format.

        Args:
            data: Report data
            output_path: Output file path
        """
        self.excel_exporter.export(data, output_path)

    def export_json(self, data: dict, output_path: Path):
        """
        Export report to JSON format.

        Args:
            data: Report data
            output_path: Output file path
        """
        self.json_exporter.export(data, output_path)

    def export_text(self, data: dict, output_path: Path):
        """
        Export report to plain text format.

        Args:
            data: Report data
            output_path: Output file path
        """
        lines = ["病历质控整改清单", "=" * 40, ""]
        lines.append(f"总计分析病历: {data.get('total_records', 0)} 份")
        lines.append(f"发现问题病历: {data.get('records_with_defects', 0)} 份")
        lines.append(f"问题总数: {data.get('total_defects', 0)} 个")
        lines.append("")

        for result in data.get("results", []):
            lines.append(f"【{result.get('record_id', 'N/A')}】")
            lines.append(f"  患者ID: {result.get('patient_id', 'N/A')}")
            lines.append(f"  问题数: {result.get('defect_count', 0)}")

            for defect in result.get("defects", []):
                severity_tag = self._severity_tag(defect.get("severity", ""))
                lines.append(
                    f"    {severity_tag} [{defect.get('location', {}).get('section', '')}] "
                    f"{defect.get('description', '')}"
                )
                if defect.get("suggestion"):
                    lines.append(f"      建议: {defect.get('suggestion', '')}")
            lines.append("")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    def _severity_tag(self, severity: str) -> str:
        """Get severity tag for display."""
        tags = {
            "critical": "[严重]",
            "major": "[重要]",
            "minor": "[一般]",
            "suggestion": "[建议]"
        }
        return tags.get(severity, f"[{severity}]")