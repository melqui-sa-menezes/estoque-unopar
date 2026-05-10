"""
Caso de uso para listar todos os produtos registrados.
"""

from contexts.product.application.dtos.product_dtos import (
    ListProductsInput,
    ListProductsOutput,
    ProductListItem,
)
from contexts.product.models import Product


class ListProductsUseCase:
    """
    Lista todos os produtos registrados no sistema.
    """

    def execute(self, input_data: ListProductsInput) -> ListProductsOutput:
        """
        Executa o caso de uso de listar produtos.

        Args:
            input_data: parâmetros da listagem

        Returns:
            Lista de produtos cadastrados
        """
        products = Product.objects.all()

        items = [ProductListItem.from_model(product) for product in products]

        return ListProductsOutput(items=items)
