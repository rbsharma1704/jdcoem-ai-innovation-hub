"""CampusMart free-shipping & student discount boundary rules (CORE-201)."""


def calculate_shipping_fee(order_total_inr: float, is_student: bool = True) -> int:
    if order_total_inr < 0:
        raise ValueError("Order total cannot be negative")
    if order_total_inr >= 500 or (is_student and order_total_inr >= 299):
        return 0
    return 40
