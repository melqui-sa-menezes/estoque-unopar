"""
Configuração do Django Admin para relatórios com geração de PDF.
"""

from typing import Any, cast

from django.contrib import admin
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpRequest, HttpResponse
from django.template.response import TemplateResponse
from django.urls import path

from contexts.report.application.dtos.report_dtos import StockMovementReportInput
from contexts.report.application.use_cases.excess_stock_report import (
    ExcessStockReportUseCase,
)
from contexts.report.application.use_cases.low_stock_report import (
    LowStockReportUseCase,
)
from contexts.report.application.use_cases.stock_movement_report import (
    StockMovementReportUseCase,
)
from contexts.report.application.use_cases.stock_position_report import (
    StockPositionReportUseCase,
)
from contexts.report.infrastructure.pdf_generator import PDFGenerator
from contexts.report.models import Report


class ReportAdminInterface(admin.ModelAdmin):
    """Interface centralizada para geração de relatórios em PDF."""

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def changelist_view(self, request: HttpRequest, extra_context: Any = None) -> TemplateResponse:
        """Exibe página customizada com links de relatórios."""
        context = {
            "reports": [
                {
                    "name": "Posição Atual do Estoque",
                    "description": "Visualize a posição atual de todos os produtos.",
                    "url": "export-pdf/stock-position/",
                    "emoji": "📊",
                },
                {
                    "name": "Estoque Baixo",
                    "description": "Produtos com quantidade abaixo do mínimo.",
                    "url": "export-pdf/low-stock/",
                    "emoji": "⚠️",
                },
                {
                    "name": "Excesso de Estoque",
                    "description": "Produtos com quantidade acima do máximo.",
                    "url": "export-pdf/excess-stock/",
                    "emoji": "⚡",
                },
                {
                    "name": "Movimentações",
                    "description": "Histórico de todas as movimentações de estoque.",
                    "url": "export-pdf/movement/",
                    "emoji": "📋",
                },
            ],
        }
        return TemplateResponse(
            request,
            "admin/report/reports_changelist.html",
            context,
        )

    def get_urls(self) -> list[Any]:
        """Registra URLs para exportação de relatórios."""
        urls = super().get_urls()
        custom_urls = [
            path(
                "export-pdf/stock-position/",
                staff_member_required(self.export_stock_position_pdf),
                name="report_report_export_stock_position",
            ),
            path(
                "export-pdf/low-stock/",
                staff_member_required(self.export_low_stock_pdf),
                name="report_report_export_low_stock",
            ),
            path(
                "export-pdf/excess-stock/",
                staff_member_required(self.export_excess_stock_pdf),
                name="report_report_export_excess_stock",
            ),
            path(
                "export-pdf/movement/",
                staff_member_required(self.export_movement_pdf),
                name="report_report_export_movement",
            ),
        ]
        return cast(list[Any], custom_urls + urls)

    def export_stock_position_pdf(self, request: HttpRequest) -> HttpResponse:
        """Gera PDF de posição atual do estoque."""
        use_case = StockPositionReportUseCase()
        report = use_case.execute()
        pdf_bytes = PDFGenerator.generate_stock_position_pdf(report)

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="relatorio_posicao_estoque.pdf"'
        return response

    def export_low_stock_pdf(self, request: HttpRequest) -> HttpResponse:
        """Gera PDF de produtos com estoque baixo."""
        use_case = LowStockReportUseCase()
        report = use_case.execute()
        pdf_bytes = PDFGenerator.generate_low_stock_pdf(report)

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="relatorio_estoque_baixo.pdf"'
        return response

    def export_excess_stock_pdf(self, request: HttpRequest) -> HttpResponse:
        """Gera PDF de produtos com excesso de estoque."""
        use_case = ExcessStockReportUseCase()
        report = use_case.execute()
        pdf_bytes = PDFGenerator.generate_excess_stock_pdf(report)

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="relatorio_excesso_estoque.pdf"'
        return response

    def export_movement_pdf(self, request: HttpRequest) -> HttpResponse:
        """Gera PDF de movimentações de estoque."""
        use_case = StockMovementReportUseCase()
        report = use_case.execute(StockMovementReportInput())
        pdf_bytes = PDFGenerator.generate_stock_movement_pdf(report)

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = (
            'attachment; filename="relatorio_movimentacoes_estoque.pdf"'
        )
        return response


admin.site.register(Report, ReportAdminInterface)
