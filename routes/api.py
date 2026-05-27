from flask import Blueprint, jsonify
from data.integrations import (
    simulate_shopify_products,
    simulate_odoo_products,
    simulate_shopify_orders,
    simulate_odoo_orders,
    simulate_payment_status,
)
from flask import request
from data.db import db
from data.models import Payment, Product, Order
import uuid

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/products')
def api_products():
    shop = simulate_shopify_products()
    odoo = simulate_odoo_products()

    combined = []
    for s, o in zip(shop, odoo):
        combined.append({
            "name": s["title"],
            "shopify_id": s["id"],
            "odoo_id": o["id"],
            "price_shopify": s["price"],
            "price_odoo": o["cost"],
            "stock_shopify": s["available"],
            "stock_odoo": o["qty_available"],
            "combined_stock": s["available"] + o["qty_available"]
        })

    return jsonify({"products": combined})


@api_bp.route('/stock')
def api_stock():
    shop = simulate_shopify_products()
    odoo = simulate_odoo_products()

    stocks = []
    for s, o in zip(shop, odoo):
        stocks.append({
            "product": s["title"],
            "shopify": s["available"],
            "odoo": o["qty_available"],
        })

    return jsonify({"stock": stocks})


@api_bp.route('/orders')
def api_orders():
    shop_orders = simulate_shopify_orders()
    odoo_orders = simulate_odoo_orders()

    merged = []
    for so, oo in zip(shop_orders, odoo_orders):
        raw_id = so["id"].lstrip('S')
        payment = simulate_payment_status(raw_id)
        merged.append({
            "customer": so["customer"],
            "shopify_id": so["id"],
            "shopify_status": so["status"],
            "odoo_id": oo["id"],
            "odoo_state": oo["state"],
            "payment_status": payment
        })

    return jsonify({"orders": merged})


@api_bp.route('/payments', methods=['POST'])
def api_create_payment():
    data = request.get_json() or {}
    order_id = data.get('order_id')
    amount = data.get('amount')
    if not order_id or not amount:
        return jsonify({"error": "order_id and amount required"}), 400

    idem = request.headers.get('Idempotency-Key') or str(uuid.uuid4())
    existing = Payment.query.filter_by(idempotency_key=idem).first()
    if existing:
        return jsonify({"payment": existing.to_dict()}), 200

    pay = Payment(order_id=order_id, amount=amount, status='pending', idempotency_key=idem)
    db.session.add(pay)
    db.session.commit()

    # simulate immediate processing
    pay.status = 'paid' if int(pay.amount) % 2 == 0 else 'failed'
    db.session.commit()

    return jsonify({"payment": pay.to_dict()}), 201


@api_bp.route('/payments/<int:payment_id>')
def api_get_payment(payment_id):
    pay = Payment.query.get_or_404(payment_id)
    return jsonify({"payment": pay.to_dict()})


@api_bp.route('/jsonrpc', methods=['POST'])
def api_jsonrpc():
    payload = request.get_json() or {}
    method = payload.get('method')
    params = payload.get('params', {})
    req_id = payload.get('id')

    result = None
    error = None

    try:
        if method in ('search_read', 'models.search_read'):
            model = params.get('model') or params.get('model_name')
            if model in ('product.product', 'product'):
                prods = [p.to_dict() for p in Product.query.all()]
                result = prods
            elif model in ('sale.order', 'order'):
                ords = [o.to_dict() for o in Order.query.all()]
                result = ords
            else:
                result = []
        else:
            error = {"code": -32601, "message": "Method not found"}
    except Exception as e:
        error = {"code": -32000, "message": str(e)}

    response = {"jsonrpc": "2.0", "id": req_id}
    if error:
        response['error'] = error
    else:
        response['result'] = result

    return jsonify(response)
