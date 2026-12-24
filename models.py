# Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
# Student No(s)#: 231805069, 231805058, 231805077
# General Comments: CSE305 Software Engineering - Sprint 1 & 2 SQLAlchemy Database Models

from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Table(db.Model):
    __tablename__ = "tables"

    id = db.Column(db.Integer, primary_key=True)
    table_number = db.Column(db.Integer, unique=True, nullable=False)

    orders = db.relationship("Order", backref="table", lazy=True)
    bills = db.relationship("Bill", backref="table", lazy=True)


class MenuItem(db.Model):
    __tablename__ = "menu_items"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(60), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "category": self.category,
        }


class Bill(db.Model):
    __tablename__ = "bills"

    id = db.Column(db.Integer, primary_key=True)
    table_id = db.Column(db.Integer, db.ForeignKey("tables.id"), nullable=False)
    open_time = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    close_time = db.Column(db.DateTime, nullable=True)
    # Allowed statuses: Open -> Closed
    status = db.Column(db.String(20), default="Open", nullable=False)

    orders = db.relationship("Order", backref="bill", lazy=True)

    def calculate_total(self):
        return round(sum(order.calculate_total() for order in self.orders), 2)


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    table_id = db.Column(db.Integer, db.ForeignKey("tables.id"), nullable=False)
    bill_id = db.Column(db.Integer, db.ForeignKey("bills.id"), nullable=True)
    order_time = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    # Allowed kitchen statuses: Confirmed -> Preparing -> Ready
    status = db.Column(db.String(20), default="Confirmed", nullable=False)
    is_locked = db.Column(db.Boolean, default=False, nullable=False)

    items = db.relationship(
        "OrderItem", backref="order", lazy=True, cascade="all, delete-orphan"
    )

    def calculate_total(self):
        return round(sum(item.get_subtotal() for item in self.items), 2)


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    menu_item_id = db.Column(
        db.Integer, db.ForeignKey("menu_items.id"), nullable=False
    )
    quantity = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(255), default="", nullable=True)

    menu_item = db.relationship("MenuItem", lazy=True)

    def get_subtotal(self):
        return round(self.quantity * self.menu_item.price, 2)


class Staff(db.Model):
    __tablename__ = "staff"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    # Roles from HW1 Domain Model: Chef, Cashier, Admin
    role = db.Column(db.String(20), nullable=False)

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password, raw_password)
