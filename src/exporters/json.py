"""
JSON Exporter

Exports medical record defect reports to JSON format.
Following Chinese hospital customary format (台账式数据).
"""

import json
from pathlib import Path


class JsonExporter:
    """Exporter for JSON format reports."""

    def export(self, data: dict, output_path: Path):
        """
        Export report to JSON file.

        Args:
            data: Report data dictionary
            output_path: Output file path
        """
        # Enrich data with summary info
        enriched = {
            "report_type": "medical_record_qc",
            "summary": {
                "total_records": data.get("total_records", 0),
                "records_with_defects": data.get("records_with_defects", 0),
                "total_defects": data.get("total_defects", 0)
            },
            "results": data.get("results", [])
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(enriched, f, ensure_ascii=False, indent=2)