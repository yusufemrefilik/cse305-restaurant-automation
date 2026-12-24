# Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
# Student No(s)#: 231805069, 231805058, 231805077
# General Comments: CSE305 Software Engineering - Sprint 2 Unit & Integration Tests (US-03, US-06, US-07, US-08, US-09)

import pytest
from app import create_app
from models import db, Table, MenuItem, Bill, Order, Staff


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
        m1 = MenuItem(name="Adana Kebap", price=510.0, category="Kebabs & Grills")
        m2 = MenuItem(name="Yayık Ayran", price=80.0, category="Drinks")

        chef = Staff(name="Ahmet Usta", username="chef", role="Chef")
        chef.set_password("123")
        cashier = Staff(name="Ayşe Kaya", username="cashier", role="Cashier")
        cashier.set_password("123")
        admin = Staff(name="Yusuf Emre", username="admin", role="Admin")
        admin.set_password("123")

        db.session.add_all([t1, t2, m1, m2, chef, cashier, admin])
        db.session.commit()

    with app.test_client() as test_client:
        yield test_client


# --- Sprint 1 Retro: Password Hashing ---

def test_password_hashing_and_invalid_login(client):
    res_bad = client.post("/login", data={"username": "chef", "password": "wrong"})
    assert res_bad.status_code == 200
    assert "Invalid username or password." in res_bad.get_data(as_text=True)

    res_ok = client.post(
        "/login", data={"username": "cashier", "password": "123"}, follow_redirects=False
    )
    assert res_ok.status_code == 302
    assert "/pos" in res_ok.headers["Location"]


# --- US-03: Customer Live Order Status Polling ---

def test_table_live_orders_endpoint(client):
    # Initially no open bill / orders
    res_empty = client.get("/api/tables/1/orders")
    assert res_empty.status_code == 200
    assert res_empty.get_json()["orders"] == []

    # Place order for Table 1
    client.post(
        "/api/orders",
        json={
            "table_number": 1,
            "items": [{"menu_item_id": 1, "quantity": 1, "note": "Acısız"}],
        },
    )

    res_orders = client.get("/api/tables/1/orders")
    assert res_orders.status_code == 200
    orders = res_orders.get_json()["orders"]
    assert len(orders) == 1
    assert orders[0]["status"] == "Confirmed"
    assert orders[0]["total"] == 510.0

    # Nonexistent table returns 404
    assert client.get("/api/tables/999/orders").status_code == 404


# --- US-06 & US-07: Cashier POS Bills, Order Locking & Closure ---

def test_pos_rbac_protection(client):
    assert client.get("/api/pos/bills").status_code == 401

    client.post("/login", data={"username": "chef", "password": "123"})
    assert client.get("/api/pos/bills").status_code == 403


def test_pos_bill_total_close_lock_and_reopen(client):
    # 1. Two orders at Table 1 should attach to the same open Bill
    r1 = client.post(
        "/api/orders",
        json={"table_number": 1, "items": [{"menu_item_id": 1, "quantity": 2}]},  # 1020
    )
    r2 = client.post(
        "/api/orders",
        json={"table_number": 1, "items": [{"menu_item_id": 2, "quantity": 3}]},  # 240
    )
    bill_id_1 = r1.get_json()["bill_id"]
    bill_id_2 = r2.get_json()["bill_id"]
    assert bill_id_1 == bill_id_2

    # 2. Cashier views open bill with auto-calculated total (1260.0)
    client.post("/login", data={"username": "cashier", "password": "123"})
    bills_res = client.get("/api/pos/bills")
    assert bills_res.status_code == 200
    bills = bills_res.get_json()["bills"]
    assert len(bills) == 1
    assert bills[0]["total"] == 1260.0
    assert len(bills[0]["orders"]) == 2

    # 3. Close bill -> locks all orders
    close_res = client.post(f"/api/bills/{bill_id_1}/close")
    assert close_res.status_code == 200
    assert close_res.get_json()["status"] == "Closed"
    assert close_res.get_json()["total"] == 1260.0

    # Closing already closed bill fails with 400
    assert client.post(f"/api/bills/{bill_id_1}/close").status_code == 400

    # Locked order cannot be updated by Chef
    order_id = r1.get_json()["order_id"]
    client.get("/logout")
    client.post("/login", data={"username": "chef", "password": "123"})
    patch_locked = client.patch(
        f"/api/orders/{order_id}/status", json={"status": "Preparing"}
    )
    assert patch_locked.status_code == 400

    # 4. Subsequent order at Table 1 opens a NEW Bill
    r3 = client.post(
        "/api/orders",
        json={"table_number": 1, "items": [{"menu_item_id": 2, "quantity": 1}]},
    )
    assert r3.get_json()["bill_id"] != bill_id_1


# --- US-08: Admin Menu CRUD & RBAC ---

def test_admin_menu_crud_and_rbac(client):
    # Non-admin denied
    assert client.get("/api/admin/menu").status_code == 401
    client.post("/login", data={"username": "cashier", "password": "123"})
    assert client.get("/api/admin/menu").status_code == 403

    # Admin login
    client.get("/logout")
    client.post("/login", data={"username": "admin", "password": "123"})

    # Create
    create_res = client.post(
        "/api/admin/menu",
        json={"name": "Künefe", "category": "Desserts", "price": 260},
    )
    assert create_res.status_code == 201
    item_id = create_res.get_json()["item"]["id"]

    # Update
    upd_res = client.put(
        f"/api/admin/menu/{item_id}",
        json={"name": "Fıstıklı Künefe", "price": 290},
    )
    assert upd_res.status_code == 200
    assert upd_res.get_json()["item"]["price"] == 290.0

    # Reflects immediately on customer menu
    menu_html = client.get("/menu/1").get_data(as_text=True)
    assert "Fıstıklı Künefe" in menu_html

    # Delete
    del_res = client.delete(f"/api/admin/menu/{item_id}")
    assert del_res.status_code == 200
    assert client.delete(f"/api/admin/menu/{item_id}").status_code == 404


# --- US-09: Admin Table Management & Duplicate Prevention ---

def test_admin_table_management_and_duplicate_check(client):
    client.post("/login", data={"username": "admin", "password": "123"})

    # Create Table 3
    res = client.post("/api/admin/tables", json={"table_number": 3})
    assert res.status_code == 201
    table_id = res.get_json()["table"]["id"]

    # Duplicate table number prevented (409)
    dup_res = client.post("/api/admin/tables", json={"table_number": 3})
    assert dup_res.status_code == 409

    # Printable QR page accessible to Admin
    qr_res = client.get("/admin/qr")
    assert qr_res.status_code == 200
    assert "Table #3" in qr_res.get_data(as_text=True)

    # Delete Table 3
    assert client.delete(f"/api/admin/tables/{table_id}").status_code == 200


# --- Delete guards: records with history must be kept ---

def _order_table_1(client):
    res = client.post(
        "/api/orders",
        json={"table_number": 1, "items": [{"menu_item_id": 1, "quantity": 1}]},
    )
    assert res.status_code == 201
    return res.get_json()["bill_id"]


def test_ordered_menu_item_cannot_be_deleted(client):
    _order_table_1(client)

    client.post("/login", data={"username": "admin", "password": "123"})
    assert client.delete("/api/admin/menu/1").status_code == 400

    client.post("/login", data={"username": "cashier", "password": "123"})
    assert client.get("/api/pos/bills").status_code == 200


def test_table_with_closed_bill_cannot_be_deleted(client):
    bill_id = _order_table_1(client)

    client.post("/login", data={"username": "cashier", "password": "123"})
    assert client.post(f"/api/bills/{bill_id}/close").status_code == 200

    client.post("/login", data={"username": "admin", "password": "123"})
    assert client.delete("/api/admin/tables/1").status_code == 400