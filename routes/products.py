from flask import Blueprint, render_template
from data.models import Product

products_bp = Blueprint('products', __name__, url_prefix='/products')


@products_bp.route('/')
def products_page():
    products = [p.to_dict() for p in Product.query.order_by(Product.id).all()]
    return render_template('products.html', products=products)
