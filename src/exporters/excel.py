"""
Excel Exporter

Exports medical record defect reports to Excel format.
Following Chinese hospital customary format (台账式报表).
"""

from pathlib import Path
from typing import Optional


class ExcelExporter:
    """Exporter for Excel format reports."""

    def export(self, data: dict, output_path: Path):
        """
        Export report to Excel file.

        Args:
            data: Report data dictionary
            output_path: Output file path
        """
        # Check if openpyxl is available
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill
        except ImportError:
            # Fallback to CSV if openpyxl not available
            self._export_csv(data, output_path)
            return

        wb = Workbook()
        ws = wb.active
        ws.title = "病历质控问题清单"

        # Header style
        header_font = Font(bold=True, size=11)
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_align = Alignment(horizontal="center", vertical="center")

        # Headers
        headers = ["病历ID", "患者ID", "问题类型", "严重程度", "科室/部位", "字段名",
                   "问题描述", "整改建议"]
        ws.append(headers)

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align

        # Data rows
        for result in data.get("results", []):
            record_id = result.get("record_id", "")
            patient_id = result.get("patient_id", "")

            for defect in result.get("defects", []):
                location = defect.get("location", {})
                row = [
                    record_id,
                    patient_id,
                    defect.get("type", ""),
                    defect.get("severity", ""),
                    location.get("section", ""),
                    location.get("field", ""),
                    defect.get("description", ""),
                    defect.get("suggestion", "")
                ]
                ws.append(row)

        # Set column widths
        col_widths = [20, 15, 15, 10, 15, 12, 40, 30]
        for i, width in enumerate(col_widths, 1):
            ws.column_dimensions[self._col_letter(i)].width = width

        wb.save(output_path)

    def _export_csv(self, data: dict, output_path: Path):
        """Fallback CSV export when openpyxl not available."""
        import csv

        with open(output_path.replace(".xlsx", ".csv"), "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["病历ID", "患者ID", "问题类型", "严重程度", "科室/部位", "字段名",
                            "问题描述", "整改建议"])

            for result in data.get("results", []):
                record_id = result.get("record_id", "")
                patient_id = result.get("patient_id", "")

                for defect in result.get("defects", []):
                    location = defect.get("location", {})
                    writer.writerow([
                        record_id,
                        patient_id,
                        defect.get("type", ""),
                        defect.get("severity", ""),
                        location.get("section", ""),
                        location.get("field", ""),
                        defect.get("description", ""),
                        defect.get("suggestion", "")
                    ])

    def _col_letter(self, col: int) -> str:
        """Convert column number to letter."""
        result = ""
        while col > 0:
            col, remainder = divmod(col - 1, 26)
            result = chr(65 + remainder) + result
        return result