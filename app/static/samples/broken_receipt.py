"""Broken receipt formatter to practice reading Python tracebacks safely with AI."""

def format_line(name: str, qty: int, unit_price: str) -> str:
    # Intentional TypeError: cannot multiply string unit_price by qty as rupees
    line_total = unit_price + qty
    return f"{name}: Rs.{line_total}"


if __name__ == "__main__":
    order = {"customer_name": "Student Demo", "item": "Grid Notebook", "qty": 2, "price": "149.00"}
    print(format_line(order["item"], order["qty"], order["price"]))
