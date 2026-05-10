"""
Caso de uso para consultar um produto pelo identificador.
"""

from contexts.product.application.dtos.product_dtos import (
    GetProductByIdInput,
    GetProductByIdOutput,
)
from contexts.product.models import Product


class GetProductByIdUseCase:
    """
    Consulta um produto pelo identificador.

    Retorna os dados do produto ou erro se não existir.
    """

    def execute(self, input_data: GetProductByIdInput) -> GetProductByIdOutput:
        """
        Executa o caso de uso de consultar produto por identificador.

        Args:
            input_data: identificador do produto

        Raises:
            Product.DoesNotExist: se produto não existe
        """
        product = Product.objects.get(id=input_data.product_id)

        return GetProductByIdOutput.from_model(product)
