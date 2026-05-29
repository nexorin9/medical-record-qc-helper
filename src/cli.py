"""
Command Line Interface for Medical Record QC Helper

Supports batch detection and single file detection modes.
Following Chinese hospital customary workflow (台账式操作).
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from .rules import RuleEngine
from .schemas import RecordAnalysisSchema, DefectSchema, LocationSchema


class CLI:
    """Command line interface for medical record quality control."""

    def __init__(self):
        """Initialize CLI with rule engine."""
        self.rule_engine = RuleEngine()

    def run(self, args: Optional[list[str]] = None) -> int:
        """
        Run the CLI with given arguments.

        Args:
            args: Command line arguments (uses sys.argv if None)

        Returns:
            Exit code (0 for success, non-zero for error)
        """
        parser = self._create_parser()
        parsed_args = parser.parse_args(args)

        if parsed_args.command is None:
            parser.print_help()
            return 0

        try:
            if parsed_args.command == "analyze":
                return self._cmd_analyze(parsed_args)
            elif parsed_args.command == "batch":
                return self._cmd_batch(parsed_args)
            elif parsed_args.command == "export":
                return self._cmd_export(parsed_args)
            else:
                parser.print_help()
                return 0
        except Exception as e:
            print(f"错误: {e}", file=sys.stderr)
            return 1

    def _create_parser(self) -> argparse.ArgumentParser:
        """Create argument parser."""
        parser = argparse.ArgumentParser(
            description="病历质控助手 - Medical Record QC Helper",
            formatter_class=argparse.RawDescriptionHelpFormatter
        )

        subparsers = parser.add_subparsers(dest="command", help="子命令")

        # Analyze single record
        analyze_parser = subparsers.add_parser(
            "analyze",
            help="分析单份病历"
        )
        analyze_parser.add_argument(
            "file",
            type=str,
            help="病历文件路径 (JSON格式)"
        )
        analyze_parser.add_argument(
            "--output", "-o",
            type=str,
            help="输出文件路径"
        )
        analyze_parser.add_argument(
            "--format", "-f",
            choices=["json", "excel", "text"],
            default="json",
            help="输出格式"
        )

        # Batch analyze
        batch_parser = subparsers.add_parser(
            "batch",
            help="批量分析病历"
        )
        batch_parser.add_argument(
            "directory",
            type=str,
            help="病历文件夹路径"
        )
        batch_parser.add_argument(
            "--output", "-o",
            type=str,
            help="输出文件路径"
        )
        batch_parser.add_argument(
            "--format", "-f",
            choices=["json", "excel", "text"],
            default="json",
            help="输出格式"
        )
        batch_parser.add_argument(
            "--pattern", "-p",
            type=str,
            default="*.json",
            help="文件匹配模式"
        )

        # Export report
        export_parser = subparsers.add_parser(
            "export",
            help="导出分析报告"
        )
        export_parser.add_argument(
            "input",
            type=str,
            help="输入分析结果文件"
        )
        export_parser.add_argument(
            "output",
            type=str,
            help="输出报告文件"
        )
        export_parser.add_argument(
            "--format", "-f",
            choices=["json", "excel", "text"],
            default="excel",
            help="输出格式"
        )

        return parser

    def _cmd_analyze(self, args: argparse.Namespace) -> int:
        """Analyze a single medical record."""
        input_path = Path(args.file)

        if not input_path.exists():
            print(f"错误: 文件不存在 - {input_path}", file=sys.stderr)
            return 1

        # Load record
        with open(input_path, "r", encoding="utf-8") as f:
            record_data = json.load(f)

        # Convert to schema
        record = self._parse_record(record_data)

        # Set record content if available
        if "content" in record_data:
            self.rule_engine.set_record_content(
                record.record_id,
                record_data["content"]
            )

        # Run detection
        summary = self.rule_engine.detect(record)

        # Output result
        result = summary.to_dict()

        if args.output:
            output_path = Path(args.output)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"分析完成，结果已保存到: {output_path}")
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))

        return 0

    def _cmd_batch(self, args: argparse.Namespace) -> int:
        """Batch analyze medical records."""
        input_dir = Path(args.directory)

        if not input_dir.exists():
            print(f"错误: 目录不存在 - {input_dir}", file=sys.stderr)
            return 1

        # Find files
        pattern = args.pattern
        files = list(input_dir.glob(pattern))

        if not files:
            print(f"警告: 未找到匹配模式的文件 - {pattern}", file=sys.stderr)
            return 1

        print(f"找到 {len(files)} 个文件，开始分析...")

        results = []
        for file_path in files:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    record_data = json.load(f)

                record = self._parse_record(record_data)

                if "content" in record_data:
                    self.rule_engine.set_record_content(
                        record.record_id,
                        record_data["content"]
                    )

                summary = self.rule_engine.detect(record)
                results.append(summary.to_dict())
                print(f"  ✓ {file_path.name}")
            except Exception as e:
                print(f"  ✗ {file_path.name}: {e}", file=sys.stderr)

        # Output batch result
        batch_result = {
            "total_records": len(files),
            "records_with_defects": sum(1 for r in results if r["defect_count"] > 0),
            "total_defects": sum(r["defect_count"] for r in results),
            "results": results
        }

        if args.output:
            output_path = Path(args.output)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(batch_result, f, ensure_ascii=False, indent=2)
            print(f"批量分析完成，结果已保存到: {output_path}")
        else:
            print(json.dumps(batch_result, ensure_ascii=False, indent=2))

        return 0

    def _cmd_export(self, args: argparse.Namespace) -> int:
        """Export analysis report as plain text."""
        input_path = Path(args.input)
        output_path = Path(args.output)

        if not input_path.exists():
            print(f"错误: 文件不存在 - {input_path}", file=sys.stderr)
            return 1

        # Load analysis result
        with open(input_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Simple text export
        lines = ["病历质控分析报告", "=" * 40, ""]
        lines.append(f"总计分析病历: {data.get('total_records', 0)} 份")
        lines.append(f"发现问题病历: {data.get('records_with_defects', 0)} 份")
        lines.append(f"问题总数: {data.get('total_defects', 0)} 个")
        lines.append("")

        for result in data.get("results", []):
            lines.append(f"病历ID: {result.get('record_id', 'N/A')}")
            lines.append(f"  问题数: {result.get('defect_count', 0)}")
            for defect in result.get("defects", []):
                lines.append(f"  - [{defect.get('severity', '')}] {defect.get('description', '')}")
            lines.append("")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        print(f"报告已导出到: {output_path}")
        return 0

    def _parse_record(self, data: dict) -> RecordAnalysisSchema:
        """Parse record data into schema."""
        defects = []
        for d in data.get("defects", []):
            location = LocationSchema(
                section=d.get("location", {}).get("section", ""),
                field=d.get("location", {}).get("field"),
                line=d.get("location", {}).get("line"),
                record_id=d.get("location", {}).get("record_id")
            )
            defect = DefectSchema(
                id=d.get("id", ""),
                type=d.get("type", ""),
                severity=d.get("severity", ""),
                location=location,
                description=d.get("description", ""),
                suggestion=d.get("suggestion", ""),
                related_field=d.get("related_field")
            )
            defects.append(defect)

        return RecordAnalysisSchema(
            record_id=data.get("record_id", ""),
            patient_id=data.get("patient_id"),
            defect_count=data.get("defect_count", 0),
            critical_count=data.get("critical_count", 0),
            major_count=data.get("major_count", 0),
            defects=defects
        )


def main():
    """Main entry point."""
    cli = CLI()
    sys.exit(cli.run())


if __name__ == "__main__":
    main()