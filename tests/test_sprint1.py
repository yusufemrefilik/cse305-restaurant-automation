# Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
# Student No(s)#: 231805069, 231805058, 231805077
# General Comments: CSE305 Software Engineering - Sprint 1 Unit & Integration Tests (T2.5 & T5.3)

import pytest
from app import create_app
from models import db, Table, MenuItem, Order, Staff


@pytest.fixture
def client():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        }
    )

    with app.app_context():
        t1 = Table(table_number=1)
        t2 = Table(table_number=2)
        m1 = MenuItem(name="Izgara Köfte", price=310.0, category="Main Courses")
        m2 = MenuItem(name="Ayran", price=45.0, category="Drinks")
        chef = Staff(name="Ahmet Usta", username="chef", role="Chef")
        chef.set_password("123")
        cashier = Staff(name="Ayşe Kaya", username="cashier", role="Cashier")
        cashier.set_password("123")

        db.session.add_all([t1, t2, m1, m2, chef, cashier])
        db.session.commit()

    with app.test_client() as test_client:
        yield test_client


# --- T2.5: Unit Tests for Menu Retrieval & Order Creation (US-01 & US-02) ---


def test_menu_route_returns_categorized_items(client):
    res = client.get("/menu/1")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "Main Courses" in html
    assert "Drinks" in html
    assert "Izgara Köfte" in html


def test_menu_route_invalid_table_returns_404(client):
    res = client.get("/menu/999")
    assert res.status_code == 404


def test_create_order_success(client):
    payload = {
        "table_number": 1,
        "items": [
            {"menu_item_id": 1, "quantity": 2, "note": "Az pişmiş"},
            {"menu_item_id": 2, "quantity": 1, "note": ""},
        ],
    }
    res = client.post("/api/orders", json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert data["table_number"] == 1
    assert data["status"] == "Confirmed"
    assert data["order_id"] == 1


def test_create_order_validation_errors(client):
    # Empty cart
    res_empty = client.post("/api/orders", json={"table_number": 1, "items": []})
    assert res_empty.status_code == 400

    # Zero or negative quantity
    res_qty = client.post(
        "/api/orders",
        json={"table_number": 1, "items": [{"menu_item_id": 1, "quantity": 0}]},
    )
    assert res_qty.status_code == 400

    # Nonexistent table
    res_table = client.post(
        "/api/orders",
        json={"table_number": 77, "items": [{"menu_item_id": 1, "quantity": 1}]},
    )
    assert res_table.status_code == 404


# --- T5.3: End-to-End Integration Tests for Customer -> KDS Flow (US-04 & US-05) ---


def test_kds_role_based_access_control(client):
    # Unauthenticated request
    res_unauth = client.get("/api/kds/orders")
    assert res_unauth.status_code == 401

    # Wrong role (Cashier trying to access KDS)
    client.post("/login", data={"username": "cashier", "password": "123"})
    res_forbidden = client.get("/api/kds/orders")
    assert res_forbidden.status_code == 403


def test_customer_to_kds_end_to_end_flow(client):
    # 1. Customers at Table #2 and Table #1 submit orders
    client.post(
        "/api/orders",
        json={
            "table_number": 2,
            "items": [{"menu_item_id": 1, "quantity": 1, "note": "Acısız"}],
        },
    )
    client.post(
        "/api/orders",
        json={
            "table_number": 1,
            "items": [{"menu_item_id": 2, "quantity": 3, "note": ""}],
        },
    )

    # 2. Chef logs in and fetches KDS queue
    login_res = client.post(
        "/login", data={"username": "chef", "password": "123"}, follow_redirects=False
    )
    assert login_res.status_code == 302

    kds_res = client.get("/api/kds/orders")
    assert kds_res.status_code == 200
    orders = kds_res.get_json()["orders"]
    assert len(orders) == 2
    # Chronological order: Table #2 first, Table #1 second
    assert orders[0]["table_number"] == 2
    assert orders[0]["items"][0]["note"] == "Acısız"
    assert orders[1]["table_number"] == 1

    order_id = orders[0]["id"]

    # 3. Invalid transition (Confirmed -> Ready directly) must fail with 400
    bad_patch = client.patch(
        f"/api/orders/{order_id}/status", json={"status": "Ready"}
    )
    assert bad_patch.status_code == 400

    # 4. Valid transition: Confirmed -> Preparing
    prep_res = client.patch(
        f"/api/orders/{order_id}/status", json={"status": "Preparing"}
    )
    assert prep_res.status_code == 200
    assert prep_res.get_json()["status"] == "Preparing"

    # 5. Valid transition: Preparing -> Ready (removes order from active KDS queue)
    ready_res = client.patch(
        f"/api/orders/{order_id}/status", json={"status": "Ready"}
    )
    assert ready_res.status_code == 200
    assert ready_res.get_json()["status"] == "Ready"

    kds_after = client.get("/api/kds/orders").get_json()["orders"]
    assert len(kds_after) == 1
    assert kds_after[0]["table_number"] == 1
