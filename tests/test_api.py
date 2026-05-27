import pytest
from app import app, db
from data.models import Product, Order


@pytest.fixture
def client(tmp_path):
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        db.init_app(app)
        db.create_all()
        # seed
        db.session.add(Product(name='A', stock=5, price=100))
        db.session.add(Product(name='B', stock=20, price=200))
        db.session.add(Order(id=1, customer='X', status='Pagado'))
        db.session.commit()
    with app.test_client() as client:
        yield client


def test_products_api(client):
    rv = client.get('/api/products')
    assert rv.status_code == 200
    data = rv.get_json()
    assert 'products' in data
    assert len(data['products']) >= 2


def test_orders_api(client):
    rv = client.get('/api/orders')
    assert rv.status_code == 200
    data = rv.get_json()
    assert 'orders' in data
    assert len(data['orders']) >= 1


def test_payments_flow(client):
    # create payment
    rv = client.post('/api/payments', json={'order_id': 1, 'amount': 100}, headers={'Idempotency-Key': 'abc'})
    assert rv.status_code in (200, 201)
    data = rv.get_json()
    assert 'payment' in data
    pid = data['payment']['id']

    # get payment
    rv2 = client.get(f'/api/payments/{pid}')
    assert rv2.status_code == 200
    data2 = rv2.get_json()
    assert data2['payment']['id'] == pid


def test_jsonrpc_products(client):
    payload = {"jsonrpc": "2.0", "method": "search_read", "params": {"model": "product.product"}, "id": 1}
    rv = client.post('/api/jsonrpc', json=payload)
    assert rv.status_code == 200
    data = rv.get_json()
    assert 'result' in data
