from flask import Flask, render_template

from routes import products_bp, orders_bp, payments_bp
from routes.api import api_bp
from data.db import db
from flask_migrate import Migrate
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_SORT_KEYS'] = False

db.init_app(app)
Migrate(app, db)
CORS(app)
Limiter(key_func=get_remote_address, app=app, default_limits=["200 per day", "50 per hour"])

app.register_blueprint(products_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(payments_bp)
app.register_blueprint(api_bp)

with app.app_context():
    from data.models import Product, Order
    from data.data import products as sample_products, orders as sample_orders

    db.create_all()

    if Product.query.count() == 0:
        for p in sample_products:
            db.session.add(Product(name=p['name'], stock=p['stock'], price=p['price']))

    if Order.query.count() == 0:
        for o in sample_orders:
            db.session.add(Order(id=o['id'], customer=o['customer'], status=o['status']))

    db.session.commit()


@app.template_filter('currency')
def currency_filter(value):
    try:
        return f"${value:,.0f}"
    except Exception:
        return value


@app.route('/')
def home():
    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True)