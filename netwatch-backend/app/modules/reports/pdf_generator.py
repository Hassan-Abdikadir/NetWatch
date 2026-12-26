import io
from datetime import datetime, timezone
from typing import Sequence

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_devices_pdf(devices: Sequence, org_name: str = "NetWatch Enterprise") -> bytes:
    """Generate a branded PDF infrastructure summary report using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="NetWatch Infrastructure Report")
    styles = getSampleStyleSheet()

    elements = [
        Paragraph(f"<b>NetWatch Infrastructure Report</b>", styles["Title"]),
        Paragraph(
            f"Organization: {org_name} &nbsp;|&nbsp; Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            styles["Normal"],
        ),
        Spacer(1, 16),
    ]

    table_data = [["Name", "IP Address", "Type", "Status", "CPU %", "RAM %", "Latency (ms)"]]
    for d in devices:
        table_data.append(
            [
                d.name,
                d.ip_address,
                d.device_type.replace("_", " ").title(),
                d.status.upper(),
                f"{d.latest_cpu or 0:.1f}",
                f"{d.latest_memory or 0:.1f}",
                f"{d.latest_latency_ms or 0:.1f}",
            ]
        )

    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102A43")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
