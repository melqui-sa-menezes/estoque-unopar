"""
Gerador de relatórios em PDF usando ReportLab.
"""

from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from contexts.report.application.dtos.report_dtos import (
    ExcessStockReportOutput,
    LowStockReportOutput,
    StockMovementReportOutput,
    StockPositionReportOutput,
)


class PDFGenerator:
    """Gera PDFs de relatórios de estoque."""

    @staticmethod
    def generate_stock_position_pdf(report: StockPositionReportOutput) -> bytes:
        """Gera PDF do relatório de posição atual do estoque."""
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(letter),
            rightMargin=0.5 * inch,
            leftMargin=0.5 * inch,
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#1f4788"),
            spaceAfter=12,
            alignment=TA_CENTER,
        )

        story = []

        # Título
        story.append(Paragraph("Relatório de Posição Atual do Estoque", title_style))
        story.append(Spacer(1, 0.2 * inch))

        # Data de geração
        generated_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        story.append(Paragraph(f"Gerado em: {generated_at}", styles["Normal"]))
        story.append(Spacer(1, 0.2 * inch))

        if not report.items:
            story.append(
                Paragraph(
                    "Nenhum registro disponível para este relatório.",
                    styles["Normal"],
                )
            )
        else:
            # Preparar dados da tabela
            data = [
                [
                    "Produto",
                    "Categoria",
                    "Quantidade",
                    "Preço Unit.",
                    "Depósito",
                    "Corredor",
                    "Prateleira",
                    "Posição",
                ]
            ]

            for item in report.items:
                data.append(
                    [
                        item.product_name,
                        item.category_name,
                        str(item.quantity_on_hand),
                        f"${item.unit_price:.2f}",
                        item.warehouse,
                        item.aisle,
                        item.shelf,
                        item.position,
                    ]
                )

            # Criar tabela
            table = Table(data, colWidths=[1.5 * inch] * 8)
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4788")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, 0), 9),
                        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [colors.white, colors.HexColor("#f0f0f0")],
                        ),
                        ("FONTSIZE", (0, 1), (-1, -1), 8),
                    ]
                )
            )

            story.append(table)

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def generate_low_stock_pdf(report: LowStockReportOutput) -> bytes:
        """Gera PDF do relatório de produtos com estoque baixo."""
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.5 * inch,
            leftMargin=0.5 * inch,
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#c41e3a"),
            spaceAfter=12,
            alignment=TA_CENTER,
        )

        story = []

        # Título
        story.append(Paragraph("Relatório de Estoque Baixo", title_style))
        story.append(Spacer(1, 0.2 * inch))

        # Data de geração
        generated_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        story.append(Paragraph(f"Gerado em: {generated_at}", styles["Normal"]))
        story.append(Spacer(1, 0.2 * inch))

        if not report.items:
            story.append(
                Paragraph(
                    "Nenhum produto com estoque baixo no momento.",
                    styles["Normal"],
                )
            )
        else:
            # Preparar dados da tabela
            data = [
                [
                    "Produto",
                    "Quantidade",
                    "Estoque Mínimo",
                    "Localização",
                ]
            ]

            for item in report.items:
                data.append(
                    [
                        item.product_name,
                        str(item.quantity_on_hand),
                        str(item.minimum_stock_level),
                        item.stock_location,
                    ]
                )

            # Criar tabela
            table = Table(data, colWidths=[2.5 * inch, 1.5 * inch, 1.5 * inch, 1.5 * inch])
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#c41e3a")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, 0), 10),
                        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [colors.white, colors.HexColor("#ffe6e6")],
                        ),
                    ]
                )
            )

            story.append(table)

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def generate_excess_stock_pdf(report: ExcessStockReportOutput) -> bytes:
        """Gera PDF do relatório de produtos com excesso de estoque."""
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.5 * inch,
            leftMargin=0.5 * inch,
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#ff9900"),
            spaceAfter=12,
            alignment=TA_CENTER,
        )

        story = []

        # Título
        story.append(Paragraph("Relatório de Excesso de Estoque", title_style))
        story.append(Spacer(1, 0.2 * inch))

        # Data de geração
        generated_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        story.append(Paragraph(f"Gerado em: {generated_at}", styles["Normal"]))
        story.append(Spacer(1, 0.2 * inch))

        if not report.items:
            story.append(
                Paragraph(
                    "Nenhum produto com excesso de estoque no momento.",
                    styles["Normal"],
                )
            )
        else:
            # Preparar dados da tabela
            data = [
                [
                    "Produto",
                    "Quantidade",
                    "Estoque Máximo",
                    "Localização",
                ]
            ]

            for item in report.items:
                data.append(
                    [
                        item.product_name,
                        str(item.quantity_on_hand),
                        str(item.maximum_stock_level),
                        item.stock_location,
                    ]
                )

            # Criar tabela
            table = Table(data, colWidths=[2.5 * inch, 1.5 * inch, 1.5 * inch, 1.5 * inch])
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ff9900")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, 0), 10),
                        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [colors.white, colors.HexColor("#fff5e6")],
                        ),
                    ]
                )
            )

            story.append(table)

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def generate_stock_movement_pdf(report: StockMovementReportOutput) -> bytes:
        """Gera PDF do relatório de movimentações de estoque."""
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(letter),
            rightMargin=0.5 * inch,
            leftMargin=0.5 * inch,
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#1f4788"),
            spaceAfter=12,
            alignment=TA_CENTER,
        )

        story = []

        # Título
        story.append(Paragraph("Relatório de Movimentações de Estoque", title_style))
        story.append(Spacer(1, 0.2 * inch))

        # Data de geração
        generated_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        story.append(Paragraph(f"Gerado em: {generated_at}", styles["Normal"]))
        story.append(Spacer(1, 0.2 * inch))

        if not report.items:
            story.append(
                Paragraph(
                    "Nenhuma movimentação registrada no período.",
                    styles["Normal"],
                )
            )
        else:
            # Preparar dados da tabela
            data = [
                [
                    "Produto",
                    "Tipo",
                    "Qtd",
                    "Qtd Anterior",
                    "Qtd Posterior",
                    "Data",
                    "Observações",
                ]
            ]

            for item in report.items:
                data.append(
                    [
                        item.product_name,
                        item.movement_type,
                        str(item.quantity),
                        str(item.quantity_before),
                        str(item.quantity_after),
                        item.occurred_at.strftime("%d/%m/%Y %H:%M"),
                        item.notes[:30] if item.notes else "",
                    ]
                )

            # Criar tabela
            table = Table(
                data,
                colWidths=[
                    1.8 * inch,
                    0.8 * inch,
                    0.6 * inch,
                    0.8 * inch,
                    0.8 * inch,
                    1.2 * inch,
                    1.2 * inch,
                ],
            )
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4788")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, 0), 8),
                        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
                        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [colors.white, colors.HexColor("#f0f0f0")],
                        ),
                        ("FONTSIZE", (0, 1), (-1, -1), 7),
                    ]
                )
            )

            story.append(table)

        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
