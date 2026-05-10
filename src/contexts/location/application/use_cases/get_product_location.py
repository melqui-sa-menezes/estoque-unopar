"""
Caso de uso para consultar a localização física de um produto no depósito.
"""

from contexts.location.application.dtos.location_dtos import (
    GetProductLocationInput,
    GetProductLocationOutput,
)
from contexts.product.models import Product


class GetProductLocationUseCase:
    """
    Consulta onde um produto está armazenado no depósito.

    Retorna os dados de localização ou erro se produto não existir.
    """

    def execute(self, input_data: GetProductLocationInput) -> GetProductLocationOutput:
        """
        Executa o caso de uso de consultar localização do produto.

        Args:
            input_data: identificador do produto

        Raises:
            Product.DoesNotExist: se produto não existe
        """
        product = Product.objects.get(id=input_data.product_id)

        return GetProductLocationOutput.from_product(product)
