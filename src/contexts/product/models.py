"""
Re-export models from infrastructure layer for Django discovery.
"""

from contexts.product.infrastructure.models import Category, Product

__all__ = ["Category", "Product"]
