"""
PDF report generation for travel itineraries using ReportLab.
"""
import io
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def generate_pdf_report(trip, itinerary) -> bytes:
    """
    Build a PDF travel itinerary report.
    Returns raw PDF bytes.
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
            HRFlowable, PageBreak,
        )
        from reportlab.lib.enums import TA_CENTER, TA_LEFT

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        # ── Styles ──────────────────────────────────────────────────────────
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "TitleStyle",
            parent=styles["Title"],
            fontSize=26,
            textColor=colors.HexColor("#1a56db"),
            spaceAfter=6,
            alignment=TA_CENTER,
        )
        sub_title = ParagraphStyle(
            "SubTitle",
            parent=styles["Normal"],
            fontSize=13,
            textColor=colors.HexColor("#4b5563"),
            spaceAfter=4,
            alignment=TA_CENTER,
        )
        section_header = ParagraphStyle(
            "SectionHeader",
            parent=styles["Heading1"],
            fontSize=14,
            textColor=colors.HexColor("#1a56db"),
            spaceBefore=14,
            spaceAfter=4,
            borderPad=4,
        )
        body = ParagraphStyle(
            "BodyStyle",
            parent=styles["Normal"],
            fontSize=10,
            leading=16,
            textColor=colors.HexColor("#374151"),
        )
        muted = ParagraphStyle(
            "Muted",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#6b7280"),
            alignment=TA_CENTER,
        )

        # ── Content ──────────────────────────────────────────────────────────
        story = []

        # Header
        story.append(Paragraph("✈ Smart Travel Planner AI", title_style))
        story.append(Paragraph("Personalized Travel Itinerary Report", sub_title))
        story.append(Spacer(1, 0.3 * cm))
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#1a56db")))
        story.append(Spacer(1, 0.5 * cm))

        # Trip summary table
        summary_data = [
            ["Trip Name", trip.trip_name],
            ["Destination", trip.destination],
            ["Departure From", trip.origin],
            ["Travel Dates", f"{trip.start_date}  →  {trip.end_date}"],
            ["Duration", f"{trip.duration_days()} days"],
            ["Travellers", str(trip.num_travelers)],
            ["Budget", f"{trip.currency} {trip.budget:,.0f}"],
            ["Transport", trip.transport_type],
            ["Accommodation", trip.accommodation_type],
            ["Interests", ", ".join(trip.interests_list())],
            ["Report Generated", datetime.now().strftime("%d %B %Y, %H:%M")],
        ]

        tbl = Table(summary_data, colWidths=[5 * cm, 12 * cm])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eff6ff")),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1e40af")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 0.5 * cm))

        # Budget breakdown
        if itinerary and itinerary.budget_breakdown:
            try:
                bd = json.loads(itinerary.budget_breakdown)
                story.append(Paragraph("💰 Budget Breakdown", section_header))
                story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dbeafe")))
                story.append(Spacer(1, 0.2 * cm))

                bd_data = [["Category", "Estimated Cost"]] + [
                    [k.capitalize(), f"{trip.currency} {v:,.0f}"]
                    for k, v in bd.items()
                ]
                bd_tbl = Table(bd_data, colWidths=[9 * cm, 8 * cm])
                bd_tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a56db")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f9ff")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
                    ("PADDING", (0, 0), (-1, -1), 6),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                ]))
                story.append(bd_tbl)
                story.append(Spacer(1, 0.4 * cm))
            except Exception:
                pass

        # Day-by-day itinerary
        if itinerary and itinerary.full_itinerary:
            story.append(PageBreak())
            story.append(Paragraph("📅 Day-by-Day Itinerary", section_header))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dbeafe")))
            story.append(Spacer(1, 0.2 * cm))
            for line in itinerary.full_itinerary.split("\n"):
                if not line.strip():
                    story.append(Spacer(1, 0.15 * cm))
                elif line.startswith("## ") or line.startswith("# "):
                    story.append(Paragraph(line.replace("##", "").replace("#", "").strip(), section_header))
                elif line.startswith("**") and line.endswith("**"):
                    story.append(Paragraph(f"<b>{line.strip('*')}</b>", body))
                else:
                    story.append(Paragraph(line, body))

        # Attractions
        if itinerary and itinerary.attractions:
            story.append(PageBreak())
            story.append(Paragraph("🏛️ Top Attractions", section_header))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dbeafe")))
            story.append(Spacer(1, 0.2 * cm))
            for line in itinerary.attractions.split("\n"):
                if line.strip():
                    story.append(Paragraph(line, body))

        # Restaurants
        if itinerary and itinerary.restaurants:
            story.append(Paragraph("🍽️ Recommended Restaurants", section_header))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dbeafe")))
            story.append(Spacer(1, 0.2 * cm))
            for line in itinerary.restaurants.split("\n"):
                if line.strip():
                    story.append(Paragraph(line, body))

        # Hotels
        if itinerary and itinerary.hotels:
            story.append(Paragraph("🏨 Hotel Recommendations", section_header))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dbeafe")))
            story.append(Spacer(1, 0.2 * cm))
            for line in itinerary.hotels.split("\n"):
                if line.strip():
                    story.append(Paragraph(line, body))

        # Packing list
        if itinerary and itinerary.packing_list:
            story.append(PageBreak())
            story.append(Paragraph("🎒 Packing Checklist", section_header))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dbeafe")))
            story.append(Spacer(1, 0.2 * cm))
            for line in itinerary.packing_list.split("\n"):
                if line.strip():
                    story.append(Paragraph(line, body))

        # Safety info
        if itinerary and itinerary.safety_info:
            story.append(Paragraph("🛡️ Safety & Emergency Info", section_header))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dbeafe")))
            story.append(Spacer(1, 0.2 * cm))
            for line in itinerary.safety_info.split("\n"):
                if line.strip():
                    story.append(Paragraph(line, body))

        # Travel tips
        if itinerary and itinerary.travel_tips:
            story.append(Paragraph("💡 Travel Tips", section_header))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dbeafe")))
            story.append(Spacer(1, 0.2 * cm))
            for line in itinerary.travel_tips.split("\n"):
                if line.strip():
                    story.append(Paragraph(line, body))

        # Footer
        story.append(Spacer(1, 1 * cm))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e5e7eb")))
        story.append(Spacer(1, 0.3 * cm))
        story.append(Paragraph(
            f"Generated by Smart Travel Planner AI • Powered by IBM watsonx.ai Granite • {datetime.now().strftime('%Y')}",
            muted,
        ))

        doc.build(story)
        return buffer.getvalue()

    except ImportError:
        logger.error("reportlab not installed — PDF generation unavailable")
        return b""
    except Exception as exc:
        logger.error("PDF generation error: %s", exc)
        return b""
