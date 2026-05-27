from .models import Product, Order


def simulate_shopify_products():
    shopify = []
    base = Product.query.order_by(Product.id).all()
    for p in base:
        shopify.append({
            "id": f"S{p.id}",
            "title": p.name,
            "price": int(p.price * 1.05),
            "available": max(0, p.stock - 2)
        })
    return shopify

def simulate_odoo_products():
    odoo = []
    base = Product.query.order_by(Product.id).all()
    for p in base:
        odoo.append({
            "id": f"O{p.id}",
            "name": p.name,
            "cost": int(p.price * 0.9),
            "qty_available": p.stock
        })
    return odoo

def simulate_payment_status(order_id):
    try:
        n = int(order_id)
        return "paid" if n % 2 == 0 else "pending"
    except Exception:
        return "unknown"

def simulate_shopify_orders():
    shop_orders = []
    base = Order.query.order_by(Order.id).all()
    for o in base:
        shop_orders.append({
            "id": f"S{o.id}",
            "customer": o.customer,
            "status": "fulfilled" if o.status == "Pagado" else "open",
            "total": 100000
        })
    return shop_orders

def simulate_odoo_orders():
    odoo_orders = []
    base = Order.query.order_by(Order.id).all()
    for o in base:
        odoo_orders.append({
            "id": f"O{o.id}",
            "partner": o.customer,
            "state": "done" if o.status == "Pagado" else "draft",
            "amount_total": 100000
        })
    return odoo_orders
