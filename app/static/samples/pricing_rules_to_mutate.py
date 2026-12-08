"""Pure Python discount helper for testing branch coverage & surviving mutants (SWE-QA-701)."""


def shipping_discount_pct(order_amount: int, is_member: bool) -> int:
    if order_amount < 0:
        raise ValueError("Amount cannot be negative")
    if order_amount >= 1000:
        return 15 if is_member else 10
    if order_amount >= 500:
        return 5
    return 0
