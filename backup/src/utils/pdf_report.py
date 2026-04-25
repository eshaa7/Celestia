"""
pdf_report.py — Phase 8: PDF report generation using ReportLab.

Produces a one-page printable summary for municipal planners:
  - Header: street name + area
  - KPI table (baseline vs after)
  - Cost breakdown
  - Utility conflict warnings list
"""

from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT


# ── Brand colours ─────────────────────────────────────────────────────────────
PURPLE     = colors.HexColor("#6C63FF")
DARK_BG    = colors.HexColor("#1A1A2E")
LIGHT_TEXT = colors.HexColor("#E8E8F0")
GREEN      = colors.HexColor("#4ADE80")
RED        = colors.HexColor("#F87171")
ORANGE     = colors.HexColor("#F97316")
GREY       = colors.HexColor("#94A3B8")


def generate_report(
    street_name: str,
    area_name: str,
    kpis_before: dict,
    kpis_after: dict,
    interventions: list[dict],
    conflicts: list[str],
    total_cost_inr: float,
    conflict_multiplier: float = 1.0,
) -> bytes:
    """
    Generate a PDF report and return it as bytes.

    Args:
        street_name:        Human-readable street / corridor name.
        area_name:          Neighbourhood name (e.g. "JP Nagar, Bangalore").
        kpis_before:        Dict from compute_all_kpis (baseline).
        kpis_after:         Dict from compute_all_kpis (after interventions).
        interventions:      List of intervention metadata dicts.
        conflicts:          List of warning strings from conflict engine.
        total_cost_inr:     Total base cost (INR).
        conflict_multiplier: Average cost multiplier.

    Returns:
        PDF as bytes.
    """
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm,  bottomMargin=2 * cm,
    )

    styles   = getSampleStyleSheet()
    elements = []

    # ── Styles ─────────────────────────────────────────────────────────────
    title_style = ParagraphStyle(
        "title", fontSize=22, fontName="Helvetica-Bold",
        textColor=PURPLE, alignment=TA_LEFT, spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "subtitle", fontSize=10, fontName="Helvetica",
        textColor=GREY, alignment=TA_LEFT, spaceAfter=2,
    )
    section_style = ParagraphStyle(
        "section", fontSize=12, fontName="Helvetica-Bold",
        textColor=PURPLE, spaceBefore=14, spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "body", fontSize=9, fontName="Helvetica",
        textColor=colors.black, spaceAfter=4, leading=14,
    )
    warning_style = ParagraphStyle(
        "warning", fontSize=9, fontName="Helvetica",
        textColor=ORANGE, spaceAfter=3, leading=13,
    )

    # ── Header ─────────────────────────────────────────────────────────────
    elements.append(Paragraph("🌆 Celestia Street Twin", title_style))
    elements.append(Paragraph(f"Urban Intervention Report — {area_name}", subtitle_style))
    elements.append(Paragraph(
        f"Generated: {datetime.now().strftime('%d %b %Y, %H:%M')}",
        subtitle_style,
    ))
    elements.append(HRFlowable(width="100%", thickness=1, color=PURPLE, spaceAfter=10))

    # ── KPI Comparison Table ────────────────────────────────────────────────
    elements.append(Paragraph("Key Performance Indicators", section_style))

    def _delta_str(before: float, after: float, lower_better: bool = True) -> str:
        diff = after - before
        pct  = (diff / before * 100) if before else 0
        arrow = "▼" if diff < 0 else "▲"
        good  = (diff < 0) == lower_better
        sign  = "+" if diff > 0 else ""
        return f"{arrow} {sign}{pct:.1f}%"

    kpi_rows = [
        ["Metric", "Baseline", "After", "Change", "Status"],
        [
            "CO₂ (kg/day)",
            f"{kpis_before['co2_kg_day']:,.1f}",
            f"{kpis_after['co2_kg_day']:,.1f}",
            _delta_str(kpis_before["co2_kg_day"], kpis_after["co2_kg_day"]),
            "✓ Better" if kpis_after["co2_kg_day"] <= kpis_before["co2_kg_day"] else "✗ Worse",
        ],
        [
            "PM2.5 (g/day)",
            f"{kpis_before['pm25_g_day']:,.1f}",
            f"{kpis_after['pm25_g_day']:,.1f}",
            _delta_str(kpis_before["pm25_g_day"], kpis_after["pm25_g_day"]),
            "✓ Better" if kpis_after["pm25_g_day"] <= kpis_before["pm25_g_day"] else "✗ Worse",
        ],
        [
            "Walkability (0–100)",
            f"{kpis_before['walkability']:.1f}",
            f"{kpis_after['walkability']:.1f}",
            _delta_str(kpis_before["walkability"], kpis_after["walkability"], lower_better=False),
            "✓ Better" if kpis_after["walkability"] >= kpis_before["walkability"] else "✗ Worse",
        ],
        [
            "Total Length (km)",
            f"{kpis_before['total_length_km']:.2f}",
            f"{kpis_after['total_length_km']:.2f}",
            "—", "—",
        ],
    ]

    kpi_table = Table(kpi_rows, colWidths=[5 * cm, 3 * cm, 3 * cm, 2.5 * cm, 2.5 * cm])
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), DARK_BG),
        ("TEXTCOLOR",    (0, 0), (-1, 0), LIGHT_TEXT),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0), 9),
        ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
        ("ALIGN",        (0, 0), (0, -1), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F8FC")]),
        ("FONTSIZE",     (0, 1), (-1, -1), 9),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDEE")),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
        ("LEFTPADDING",  (0, 0), (0, -1), 6),
        # Status column colouring
        ("TEXTCOLOR",    (4, 1), (4, -1), GREEN),
    ]))
    elements.append(kpi_table)

    # ── Interventions Applied ───────────────────────────────────────────────
    if interventions:
        elements.append(Paragraph("Interventions Applied", section_style))
        int_label = {
            "add_trees":            "🌳 Street Trees",
            "remove_lane":          "🚗 Lane Removal",
            "add_bus_stop":         "🚌 Bus Stop",
            "add_bike_lane":        "🚲 Bike Lane",
            "upgrade_led_lighting": "💡 LED Lighting Upgrade",
        }
        int_rows = [["Intervention", "Details", "Base Cost (INR)"]]
        for m in interventions:
            name = m.get("intervention", "")
            label = int_label.get(name, name)
            if name == "add_trees":
                detail = f"{m.get('n_trees',0)} trees, {m.get('canopy_type','')} canopy"
            elif name == "remove_lane":
                detail = f"Lanes: {m.get('lanes_before','')} → {m.get('lanes_after','')}"
            elif name == "upgrade_led_lighting":
                detail = f"{m.get('n_luminaires',0)} luminaires, saves {m.get('energy_saved_kwh_day',0):.1f} kWh/day"
            else:
                detail = f"Flow reduction: {m.get('flow_reduction_pct', 0):.0f}%"
            int_rows.append([label, detail, f"₹{m.get('cost_inr', 0):,.0f}"])

        int_table = Table(int_rows, colWidths=[5 * cm, 7 * cm, 4 * cm])
        int_table.setStyle(TableStyle([
            ("BACKGROUND",     (0, 0), (-1, 0), DARK_BG),
            ("TEXTCOLOR",      (0, 0), (-1, 0), LIGHT_TEXT),
            ("FONTNAME",       (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",       (0, 0), (-1, -1), 9),
            ("GRID",           (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDEE")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F8FC")]),
            ("TOPPADDING",     (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING",  (0, 0), (-1, -1), 5),
        ]))
        elements.append(int_table)

    # ── Cost Breakdown ──────────────────────────────────────────────────────
    elements.append(Paragraph("Cost Breakdown", section_style))
    final_cost = total_cost_inr * conflict_multiplier
    cost_rows = [
        ["Item", "Amount (INR)"],
        ["Base intervention cost", f"₹{total_cost_inr:,.0f}"],
        [f"Conflict multiplier (×{conflict_multiplier:.2f})", f"₹{final_cost - total_cost_inr:,.0f}"],
        ["Total estimated cost", f"₹{final_cost:,.0f}"],
    ]
    cost_table = Table(cost_rows, colWidths=[10 * cm, 6 * cm])
    cost_table.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1, 0), DARK_BG),
        ("TEXTCOLOR",      (0, 0), (-1, 0), LIGHT_TEXT),
        ("FONTNAME",       (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME",       (0, 3), (-1, 3), "Helvetica-Bold"),
        ("FONTSIZE",       (0, 0), (-1, -1), 9),
        ("GRID",           (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDEE")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F8FC")]),
        ("BACKGROUND",     (0, 3), (-1, 3), colors.HexColor("#EEE8FF")),
        ("TOPPADDING",     (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 5),
    ]))
    elements.append(cost_table)

    # ── Utility Conflict Warnings ───────────────────────────────────────────
    if conflicts:
        elements.append(Paragraph("Utility Conflict Warnings", section_style))
        elements.append(Paragraph(
            "The following utility infrastructure may be impacted by the proposed interventions. "
            "Field surveys and permits are required before work commences.",
            body_style,
        ))
        for w in conflicts[:20]:  # cap at 20 to keep report concise
            elements.append(Paragraph(f"⚠ {w}", warning_style))
    else:
        elements.append(Spacer(1, 0.5 * cm))
        elements.append(Paragraph(
            "✅ No utility conflicts detected for the selected interventions.",
            body_style,
        ))

    # ── Footer ──────────────────────────────────────────────────────────────
    elements.append(Spacer(1, 1 * cm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=GREY))
    elements.append(Paragraph(
        "Celestia Street Twin | Data: OpenStreetMap | Emissions: CPCB India | Grid factor: CEA 2023",
        ParagraphStyle("footer", fontSize=7, textColor=GREY, alignment=TA_CENTER, spaceBefore=4),
    ))

    doc.build(elements)
    return buf.getvalue()
