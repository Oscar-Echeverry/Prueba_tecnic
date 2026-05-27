from flask import Blueprint, render_template
from data.models import Order

payments_bp = Blueprint('payments', __name__, url_prefix='/payments')


@payments_bp.route('/')
def payments_page():
    orders = [o.to_dict() for o in Order.query.order_by(Order.id).all()]
    return render_template('payments.html', orders=orders)
