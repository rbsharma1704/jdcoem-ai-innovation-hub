"""Shared default shopping cart bug: items leak between different student orders."""

def add_item(item_name: str, cart=[]):
    cart.append(item_name)
    return cart


if __name__ == "__main__":
    arun_cart = add_item("USB-C Cable")
    priya_cart = add_item("Lab Notebook")
    print("Arun cart:", arun_cart)
    print("Priya cart (should NOT have USB-C Cable!):", priya_cart)
