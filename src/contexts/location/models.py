"""
Re-export models from infrastructure layer for Django discovery.
"""

from contexts.location.infrastructure.models import StockLocation

__all__ = ["StockLocation"]
