"""
Caso de uso para atualizar a localização física de um produto no depósito.
"""

from contexts.location.application.dtos.location_dtos import (
    UpdateProductLocationInput,
    UpdateProductLocationOutput,
)
from contexts.location.models import StockLocation
from contexts.product.models import Product


class UpdateProductLocationUseCase:
    """
    Atualiza a localização de um produto no depósito.

    Valida produto e nova localização, registra mudança e persiste.
    """

    def execute(self, input_data: UpdateProductLocationInput) -> UpdateProductLocationOutput:
        """
        Executa o caso de uso de atualizar localização do produto.

        Valida entrada, verifica produto e localização, atualiza.

        Args:
            input_data: identificador do produto e nova localização

        Raises:
            Product.DoesNotExist: se produto não existe
            StockLocation.DoesNotExist: se nova localização não existe
        """
        # Buscar produto (lança Product.DoesNotExist se não existir)
        product = Product.objects.get(id=input_data.product_id)

        # Guardar ID da localização anterior
        previous_location_id = product.stock_location.id

        # Buscar nova localização (lança StockLocation.DoesNotExist se não existir)
        new_location = StockLocation.objects.get(id=input_data.new_stock_location_id)

        # Atualizar localização do produto
        product.stock_location = new_location
        product.save(update_fields=["stock_location", "updated_at"])

        return UpdateProductLocationOutput.from_product(product, previous_location_id)
