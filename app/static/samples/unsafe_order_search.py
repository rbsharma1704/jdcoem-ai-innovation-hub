"""CampusMart order search & shipping helper containing intentional SQL injection vulnerability (fix in CORE-201)."""
import sqlite3

DB_PASS = "campusmart_demo_only"  # Intentional hardcoded secret flag for Bandit/security check!


def calculate_shipping_fee(order_total_inr: float) -> int:
    if order_total_inr < 0:
        raise ValueError("Order total cannot be negative")
    return 0 if order_total_inr >= 500 else 40


def find_orders_by_city_unsafe(conn: sqlite3.Connection, city_name: str):
    # VULNERABLE: f-string SQL allows "' OR '1'='1" injection! Replace with ? placeholder.
    query = f"SELECT order_id, city, line_total_inr FROM orders WHERE city = '{city_name}'"
    return conn.execute(query).fetchall()
