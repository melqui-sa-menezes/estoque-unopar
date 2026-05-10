"""
Re-export models from infrastructure layer for Django discovery.
"""

from contexts.stock.infrastructure.models import StockMovement

__all__ = ["StockMovement"]
