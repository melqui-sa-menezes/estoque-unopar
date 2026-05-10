"""
Caso de uso para registrar novos produtos no sistema.
"""

from contexts.location.models import StockLocation
from contexts.product.application.dtos.product_dtos import (
    CreateProductInput,
    CreateProductOutput,
)
from contexts.product.models import Category, Product


class CreateProductUseCase:
    """
    Registra novo produto validando dados e dependências.

    Valida categoria e localização existentes, quantidade e preço,
    e persiste produto no banco de dados.
    """

    def execute(self, input_data: CreateProductInput) -> CreateProductOutput:
        """
        Executa o caso de uso de criar produto.

        Valida entrada, verifica categoria e localização, cria produto.

        Args:
            input_data: dados do produto

        Raises:
            ValueError: se nome vazio, quantidade < 0, preço < 0
            Category.DoesNotExist: se categoria não existe
            StockLocation.DoesNotExist: se localização não existe
        """
        # Validar nome obrigatório
        if not input_data.name or not input_data.name.strip():
            raise ValueError("Nome do produto é obrigatório.")

        # Validar quantidade não-negativa
        if input_data.quantity_on_hand < 0:
            raise ValueError("Quantidade não pode ser negativa.")

        # Validar preço não-negativo
        if input_data.unit_price < 0:
            raise ValueError("Preço não pode ser negativo.")

        # Buscar categoria (lança Category.DoesNotExist se não existir)
        category = Category.objects.get(id=input_data.category_id)

        # Buscar localização (lança StockLocation.DoesNotExist se não existir)
        stock_location = StockLocation.objects.get(id=input_data.stock_location_id)

        # Criar produto
        product = Product.objects.create(
            name=input_data.name,
            category=category,
            stock_location=stock_location,
            quantity_on_hand=input_data.quantity_on_hand,
            unit_price=input_data.unit_price,
        )

        return CreateProductOutput.from_model(product)
