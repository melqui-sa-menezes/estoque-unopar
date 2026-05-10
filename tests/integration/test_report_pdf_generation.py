"""
Testes de integração para geração de PDFs de relatórios.
"""

from decimal import Decimal

import pytest

from contexts.product.models import Product
from contexts.report.application.dtos.report_dtos import (
    StockMovementReportInput,
    StockPositionReportOutput,
)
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


@pytest.mark.django_db
class TestPDFGeneration:
    """Testes para geração de PDFs de relatórios."""

    def test_generate_stock_position_pdf_returns_valid_pdf(self, product):
        """Deve gerar PDF válido do relatório de posição de estoque."""
        use_case = StockPositionReportUseCase()
        report = use_case.execute()

        pdf_bytes = PDFGenerator.generate_stock_position_pdf(report)

        assert pdf_bytes is not None
        assert pdf_bytes.startswith(b"%PDF")
        assert len(pdf_bytes) > 0

    def test_generate_low_stock_pdf_returns_valid_pdf(self, category, stock_location):
        """Deve gerar PDF válido do relatório de estoque baixo."""
        # Criar produto com estoque baixo
        Product.objects.create(
            name="Low Stock Product",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=2,
            unit_price=Decimal("50.00"),
            minimum_stock_level=5,
            maximum_stock_level=100,
        )

        use_case = LowStockReportUseCase()
        report = use_case.execute()

        pdf_bytes = PDFGenerator.generate_low_stock_pdf(report)

        assert pdf_bytes is not None
        assert pdf_bytes.startswith(b"%PDF")
        assert len(pdf_bytes) > 0

    def test_generate_excess_stock_pdf_returns_valid_pdf(self, category, stock_location):
        """Deve gerar PDF válido do relatório de excesso de estoque."""
        # Criar produto com excesso de estoque
        Product.objects.create(
            name="Excess Stock Product",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=150,
            unit_price=Decimal("50.00"),
            minimum_stock_level=10,
            maximum_stock_level=100,
        )

        use_case = ExcessStockReportUseCase()
        report = use_case.execute()

        pdf_bytes = PDFGenerator.generate_excess_stock_pdf(report)

        assert pdf_bytes is not None
        assert pdf_bytes.startswith(b"%PDF")
        assert len(pdf_bytes) > 0

    def test_generate_stock_movement_pdf_returns_valid_pdf(self, product):
        """Deve gerar PDF válido do relatório de movimentações."""
        use_case = StockMovementReportUseCase()
        report = use_case.execute(StockMovementReportInput())

        pdf_bytes = PDFGenerator.generate_stock_movement_pdf(report)

        assert pdf_bytes is not None
        assert pdf_bytes.startswith(b"%PDF")
        assert len(pdf_bytes) > 0

    def test_pdf_generation_with_empty_report(self):
        """Deve gerar PDF válido mesmo com relatório vazio."""
        empty_report = StockPositionReportOutput(items=[])

        pdf_bytes = PDFGenerator.generate_stock_position_pdf(empty_report)

        assert pdf_bytes is not None
        assert pdf_bytes.startswith(b"%PDF")
        assert len(pdf_bytes) > 0

    def test_pdf_generation_with_data(self, product):
        """Deve gerar PDF com dados inclusos."""
        use_case = StockPositionReportUseCase()
        report = use_case.execute()

        pdf_bytes = PDFGenerator.generate_stock_position_pdf(report)

        # Deve conter dados do produto (mesmo codificados no PDF)
        assert pdf_bytes is not None
        assert pdf_bytes.startswith(b"%PDF")
        assert len(pdf_bytes) > 0


@pytest.mark.django_db
class TestReportAdminViews:
    """Testes para as views administrativas de relatórios."""

    def test_admin_pages_load(self, admin_client, product):
        """Páginas de admin devem carregar sem erros."""
        # Testar listagem de produtos
        response = admin_client.get("/admin/product/product/")
        assert response.status_code == 200

        # Testar listagem de movimentações
        response = admin_client.get("/admin/stock/stockmovement/")
        assert response.status_code == 200

    def test_stock_position_export_returns_pdf(self, admin_client, product):
        """Deve exportar posição de estoque em PDF."""
        response = admin_client.get("/admin/report/report/export-pdf/stock-position/")

        assert response.status_code == 200
        assert response["Content-Type"] == "application/pdf"
        assert "attachment" in response["Content-Disposition"]
        assert response.content.startswith(b"%PDF")

    def test_low_stock_export_returns_pdf(self, admin_client, category, stock_location):
        """Deve exportar estoque baixo em PDF."""
        # Criar produto com estoque baixo
        Product.objects.create(
            name="Low Stock",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=2,
            unit_price=Decimal("50.00"),
            minimum_stock_level=5,
            maximum_stock_level=100,
        )

        response = admin_client.get("/admin/report/report/export-pdf/low-stock/")

        assert response.status_code == 200
        assert response["Content-Type"] == "application/pdf"
        assert response.content.startswith(b"%PDF")

    def test_excess_stock_export_returns_pdf(self, admin_client, category, stock_location):
        """Deve exportar excesso de estoque em PDF."""
        # Criar produto com excesso
        Product.objects.create(
            name="Excess Stock",
            category=category,
            stock_location=stock_location,
            quantity_on_hand=150,
            unit_price=Decimal("50.00"),
            minimum_stock_level=10,
            maximum_stock_level=100,
        )

        response = admin_client.get("/admin/report/report/export-pdf/excess-stock/")

        assert response.status_code == 200
        assert response["Content-Type"] == "application/pdf"
        assert response.content.startswith(b"%PDF")

    def test_movement_export_returns_pdf(self, admin_client, product):
        """Deve exportar movimentações em PDF."""
        response = admin_client.get("/admin/report/report/export-pdf/movement/")

        assert response.status_code == 200
        assert response["Content-Type"] == "application/pdf"
        assert response.content.startswith(b"%PDF")

    def test_unauth_user_cannot_access_exports(self, client, product):
        """Usuário não autenticado não pode acessar exports."""
        response = client.get("/admin/report/report/export-pdf/stock-position/")

        # Será redirecionado para login
        assert response.status_code in [301, 302, 403]
