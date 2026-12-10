"""
Automated Executive Diagnostic Report Generator for ADIRE.
Produces structured advisory recommendations and downloadable PDF summaries.
"""

from typing import List
from fpdf import FPDF
from src.models import AgribusinessEntity
from src.engine import ReadinessEngine


class DiagnosticReportGenerator:
    """Generates tailored recommendations and PDF executive reports."""

    @staticmethod
    def generate_recommendations(entity: AgribusinessEntity) -> List[str]:
        """Identifies weakest pillars (< 65) and returns targeted interventions."""
        recs: List[str] = []
        scores = entity.pillar_scores

        if scores.get("Financial Health", 100) < 65:
            recs.append(
                "Financial Health: Restructure short-term liabilities and improve EBITDA margin "
                "through cost-of-goods tracking to raise DSCR above 2.0x."
            )
        if scores.get("Operational Performance", 100) < 65:
            recs.append(
                "Operational Performance: Invest in post-harvest storage/cold-chain controls "
                "and agronomic/veterinary extension to close the output benchmark gap."
            )
        if scores.get("Market Readiness", 100) < 65:
            recs.append(
                "Market Readiness: Formalize at least 2 multi-season off-take contracts and "
                "diversify buyer channels to reduce single-buyer concentration risk."
            )
        if scores.get("Management Capacity", 100) < 65:
            recs.append(
                "Management Capacity: Transition from manual books to digital farm accounting "
                "and formalize board/management governance protocols."
            )
        if scores.get("Key Risks", 100) < 65:
            recs.append(
                "Key Risks: Adopt agricultural index insurance, climate-smart water harvesting, "
                "and strict biosecurity SOPs."
            )
        if scores.get("Growth Readiness", 100) < 65:
            recs.append(
                "Growth Readiness: Commission an external financial audit and prepare a 3-year "
                "capital expenditure expansion plan prior to investor pitching."
            )

        if not recs:
            recs.append(
                "Strong cross-pillar performance: Proceed to investor matchmaking and concessional "
                "growth capital structuring."
            )
        return recs

    @classmethod
    def export_pdf_bytes(cls, entity: AgribusinessEntity) -> bytes:
        """Builds a clean executive summary PDF in memory and returns raw bytes."""
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "RAGIRE DEVELOPMENT CONSULT", ln=True)

        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "ADIRE - Agribusiness Diagnostic & Investment Readiness Report", ln=True)
        pdf.ln(4)

        pdf.set_font("Helvetica", "", 11)
        tier = ReadinessEngine.classify_readiness(entity.readiness_index)
        pdf.cell(0, 7, f"Client Name: {entity.name} ({entity.enterprise_id})", ln=True)
        pdf.cell(0, 7, f"Enterprise Type: {entity.enterprise_type} | Region: {entity.region}", ln=True)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(
            0, 8, f"Overall Investment Readiness Index: {entity.readiness_index}/100 - {tier}", ln=True
        )
        pdf.ln(4)

        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Diagnostic Pillar Breakdown", ln=True)
        pdf.set_font("Helvetica", "", 11)
        for pillar, score in entity.pillar_scores.items():
            pdf.cell(0, 7, f"  - {pillar}: {score:.2f} / 100", ln=True)

        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Priority Advisory Recommendations", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for rec in cls.generate_recommendations(entity):
            pdf.multi_cell(0, 6, f"* {rec}")
            pdf.ln(1)

        return bytes(pdf.output())