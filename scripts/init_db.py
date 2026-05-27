from app import app
from data.db import db
from data.models import Product, Order
from data.data import products as sample_products, orders as sample_orders

def seed():
    with app.app_context():
        db.create_all()
        for p in sample_products:
            if not Product.query.filter_by(name=p['name']).first():
                db.session.add(Product(name=p['name'], stock=p['stock'], price=p['price']))
        for o in sample_orders:
            if not Order.query.get(o['id']):
                db.session.add(Order(id=o['id'], customer=o['customer'], status=o['status']))
        db.session.commit()

if __name__ == '__main__':
    seed()
    print('SQLite database initialized and seeded at data.db')
