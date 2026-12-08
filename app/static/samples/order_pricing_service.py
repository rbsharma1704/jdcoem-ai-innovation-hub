"""Starter billing file with intentional float, missing-key, and promo-case bugs (CORE-101)."""

def calculate_order_total(items: list, promo_code: str = "") -> float:
    subtotal = 0.0
    for item in items:
        price = float(item["price"])
        qty = int(item["qty"])
        # Bug 1: crashes with KeyError if 'discount' key is absent
        discount = item["discount"]
        subtotal += (price * qty) - discount

    # Bug 2: case-sensitive promo comparison misses 'campus10'
    if promo_code == "CAMPUS10":
        subtotal *= 0.90

    # Bug 3: binary float rounding drift on rupees/paise
    gst = subtotal * 0.18
    return round(subtotal + gst, 2)


if __name__ == "__main__":
    sample = [{"name": "Notebook", "price": 19.99, "qty": 3, "discount": 0}]
    print("Actual total:", calculate_order_total(sample, "campus10"))
    # Try uncommenting below to trigger KeyError:
    # print(calculate_order_total([{"name": "Pen", "price": 10.0, "qty": 2}]))
