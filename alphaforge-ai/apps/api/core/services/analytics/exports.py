import json
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class ExportManager:
    """
    Export Manager for AlphaForge AI.
    Converts and formats analytical reports to CSV, JSON, Markdown, and mock Excel/PDF.
    """

    @classmethod
    def export_to_json(cls, data: Dict[str, Any]) -> str:
        """
        Formats report output structure to JSON.
        """
        return json.dumps(data, indent=2)

    @classmethod
    def export_to_csv(cls, key_metrics: Dict[str, Any]) -> str:
        """
        Formats flat KPI dictionary or nested stats list to CSV.
        """
        lines = ["Metric,Value"]
        
        # Pull flat fields from data
        for k, v in key_metrics.items():
            if isinstance(v, (int, float, str, bool)):
                lines.append(f"{k},{v}")
            elif isinstance(v, dict):
                # Flatten single-level dictionary
                for sub_k, sub_v in v.items():
                    if isinstance(sub_v, (int, float, str)):
                        lines.append(f"{k}.{sub_k},{sub_v}")
        return "\n".join(lines)

    @classmethod
    def export_to_markdown(cls, report: Dict[str, Any]) -> str:
        """
        Formats report payload to markdown.
        """
        md = []
        md.append(f"# {report.get('title', 'Analytics Report')}")
        md.append(f"**Workspace:** {report.get('workspace_id')}")
        md.append(f"**Time range:** {report.get('time_range')}")
        md.append(f"**Generated:** {report.get('generated_at')}")
        md.append("\n## Core Metrics")
        for k, v in report.get("kpis", {}).items():
            md.append(f"- **{k.replace('_', ' ').title()}:** {v}")
        
        md.append("\n## Report Details")
        for sec in report.get("sections", []):
            md.append(f"### {sec['name']}")
            md.append(sec['content'])
            md.append("")
        return "\n".join(md)

    @classmethod
    def export_to_excel_mock(cls, report: Dict[str, Any]) -> bytes:
        """
        Returns mock binary excel representation stream.
        """
        csv_form = cls.export_to_csv(report.get("kpis", {}))
        # Simple simulated Excel conversion
        xml_mock = f"""<?xml version="1.0"?>
<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet">
  <Worksheet name="Report">
    <Table>
      {csv_form}
    </Table>
  </Worksheet>
</Workbook>"""
        return xml_mock.encode("utf-8")

    @classmethod
    def export_to_pdf_mock(cls, report: Dict[str, Any]) -> bytes:
        """
        Returns mock binary PDF representation stream.
        """
        md_form = cls.export_to_markdown(report)
        pdf_mock = f"""%PDF-1.4
%Report Title: {report.get('title')}
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>
endobj
4 0 obj
<< /Length {len(md_form)} >>
stream
{md_form}
endstream
endobj
xref
0 5
0000000000 65535 f
trailer
<< /Size 5 /Root 1 0 R >>
startxref
%%EOF"""
        return pdf_mock.encode("utf-8")

# Global instance
export_manager = ExportManager()
