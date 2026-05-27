from flask import Blueprint, render_template
from data.models import Order

orders_bp = Blueprint('orders', __name__, url_prefix='/orders')


@orders_bp.route('/')
def orders_page():
    orders = [o.to_dict() for o in Order.query.order_by(Order.id).all()]
    return render_template('orders.html', orders=orders)
