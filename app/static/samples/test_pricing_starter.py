"""Starter Pytest file for Campus Billing Engine (CORE-101)."""
from decimal import Decimal
import pytest
from order_pricing_service import calculate_order_total


def test_normal_order_with_promo():
    items = [{"name": "Book", "price": "100.00", "qty": 2}]
    total = calculate_order_total(items, "campus10")
    assert total == Decimal("212.40")  # (200 * 0.9) * 1.18
