# Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
# Student No(s)#: 231805069, 231805058, 231805077
# General Comments: CSE305 Software Engineering - Sprint 1 & 2 Flask Application & REST APIs

import os
from datetime import datetime, timezone
from functools import wraps
from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for,
)
from models import db, Table, MenuItem, Bill, Order, OrderItem, Staff
from seed import seed_initial_data

ALLOWED_TRANSITIONS = {
    "Confirmed": "Preparing",
    "Preparing": "Ready",
}


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "cse305-dev-secret-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///restaurant.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    with app.app_context():
        db.create_all()
        if not app.config.get("TESTING"):
            seed_initial_data()

    # --- Role-Based Access Control Decorator (Shared Foundation T4.1) ---
    def role_required(*roles):
        def decorator(fn):
            @wraps(fn)
            def wrapper(*args, **kwargs):
                user_role = session.get("role")
                if not user_role:
                    if request.path.startswith("/api/"):
                        return jsonify({"error": "Authentication required"}), 401
                    return redirect(url_for("login"))
                if user_role not in roles:
                    if request.path.startswith("/api/"):
                        return jsonify({"error": "Forbidden: insufficient role"}), 403
                    return (
                        render_template(
                            "error.html",
                            code=403,
                            message="Access denied for your staff role.",
                        ),
                        403,
                    )
                return fn(*args, **kwargs)

            return wrapper

        return decorator

    # --- Home / Demo Landing ---
    @app.route("/")
    def index():
        tables = Table.query.order_by(Table.table_number.asc()).all()
        return render_template("index.html", tables=tables)

    # --- Staff Login & Logout (Sprint 2: Hashed Password Verification) ---
    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = None
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            staff = Staff.query.filter_by(username=username).first()
            if staff and staff.check_password(password):
                session["staff_id"] = staff.id
                session["staff_name"] = staff.name
                session["role"] = staff.role
                if staff.role == "Chef":
                    return redirect(url_for("kds_dashboard"))
                if staff.role == "Cashier":
                    return redirect(url_for("pos_dashboard"))
                if staff.role == "Admin":
                    return redirect(url_for("admin_dashboard"))
                return redirect(url_for("index"))
            error = "Invalid username or password."
        return render_template("login.html", error=error)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    # --- US-01: Customer Categorized Digital Menu ---
    CATEGORY_ORDER = [
        "Starters & Soups",
        "Salads & Mezes",
        "Kebabs & Grills",            
        "Main Courses & Oven",
        "Desserts",
        "Drinks",
    ]
    # --- US-01: Customer Categorized Digital Menu ---
    @app.route("/menu/<int:table_number>")
    def customer_menu(table_number):
        table = Table.query.filter_by(table_number=table_number).first()
        if not table:
            return (
                render_template(
                    "error.html",
                    code=404,
                    message=f"Table #{table_number} was not found. Please scan a valid table QR code.",
                ),
                404,
            )

        items = MenuItem.query.order_by(MenuItem.id).all()
        categorized_menu = {}
        for cat in CATEGORY_ORDER:
            categorized_menu[cat] = []

        for item in items:
            categorized_menu.setdefault(item.category, []).append(item)

        categorized_menu = {k: v for k, v in categorized_menu.items() if v}

        return render_template(
            "menu.html",
            table=table,
            categorized_menu=categorized_menu,
        )
       # --- US-02 & US-06 (T6.1): Submit Customer Order (Auto-linked to Open Bill) ---
    @app.route("/api/orders", methods=["POST"])
    def create_order():
        data = request.get_json(silent=True) or {}
        table_number = data.get("table_number")
        items_payload = data.get("items")

        if not table_number or not isinstance(table_number, int):
            return jsonify({"error": "Valid table_number is required."}), 400

        table = Table.query.filter_by(table_number=table_number).first()
        if not table:
            return jsonify({"error": f"Table #{table_number} does not exist."}), 404

        if not items_payload or not isinstance(items_payload, list):
            return jsonify({"error": "Cart cannot be empty."}), 400

        # Find or open a Bill for this table (US-06 / US-07)
        open_bill = Bill.query.filter_by(table_id=table.id, status="Open").first()
        if not open_bill:
            open_bill = Bill(table_id=table.id, status="Open")
            db.session.add(open_bill)
            db.session.flush()

        order = Order(table_id=table.id, bill_id=open_bill.id, status="Confirmed")
        db.session.add(order)
        db.session.flush()

        for entry in items_payload:
            menu_item_id = entry.get("menu_item_id")
            quantity = entry.get("quantity", 0)
            note = str(entry.get("note", "")).strip()

            if not isinstance(quantity, int) or quantity <= 0:
                db.session.rollback()
                return jsonify({"error": "Item quantity must be a positive integer."}), 400

            menu_item = db.session.get(MenuItem, menu_item_id)
            if not menu_item:
                db.session.rollback()
                return jsonify({"error": f"Menu item {menu_item_id} not found."}), 404

            order_item = OrderItem(
                order_id=order.id,
                menu_item_id=menu_item.id,
                quantity=quantity,
                note=note,
            )
            db.session.add(order_item)

        db.session.commit()
        return (
            jsonify(
                {
                    "message": "Order confirmed and sent to kitchen.",
                    "order_id": order.id,
                    "bill_id": open_bill.id,
                    "table_number": table.table_number,
                    "status": order.status,
                }
            ),
            201,
        )

    # --- US-03 (T3.1): Customer Live Order Status Polling API ---
    @app.route("/api/tables/<int:table_number>/orders", methods=["GET"])
    def get_table_orders(table_number):
        table = Table.query.filter_by(table_number=table_number).first()
        if not table:
            return jsonify({"error": f"Table #{table_number} does not exist."}), 404

        open_bill = Bill.query.filter_by(table_id=table.id, status="Open").first()
        if not open_bill:
            return jsonify({"table_number": table_number, "orders": []}), 200

        orders = (
            Order.query.filter_by(bill_id=open_bill.id)
            .order_by(Order.order_time.asc(), Order.id.asc())
            .all()
        )
        result = []
        for o in orders:
            result.append(
                {
                    "id": o.id,
                    "order_time": o.order_time.strftime("%H:%M:%S"),
                    "status": o.status,
                    "total": o.calculate_total(),
                    "items": [
                        {
                            "name": oi.menu_item.name,
                            "quantity": oi.quantity,
                            "note": oi.note or "",
                        }
                        for oi in o.items
                    ],
                }
            )
        return jsonify({"table_number": table_number, "orders": result}), 200

    # --- US-04: KDS Dashboard & Active Orders API ---
    @app.route("/kds")
    @role_required("Chef")
    def kds_dashboard():
        return render_template("kds.html", staff_name=session.get("staff_name"))

    @app.route("/api/kds/orders", methods=["GET"])
    @role_required("Chef")
    def get_kds_orders():
        active_orders = (
            Order.query.filter(
                Order.status.in_(["Confirmed", "Preparing"]),
                Order.is_locked.is_(False),
            )
            .order_by(Order.order_time.asc(), Order.id.asc())
            .all()
        )
        result = []
        for o in active_orders:
            result.append(
                {
                    "id": o.id,
                    "table_number": o.table.table_number,
                    "order_time": o.order_time.strftime("%H:%M:%S"),
                    "status": o.status,
                    "items": [
                        {
                            "name": oi.menu_item.name,
                            "quantity": oi.quantity,
                            "note": oi.note or "",
                        }
                        for oi in o.items
                    ],
                }
            )
        return jsonify({"orders": result}), 200

    # --- US-05: Update Order Status (Checks Lock State) ---
    @app.route("/api/orders/<int:order_id>/status", methods=["PATCH"])
    @role_required("Chef")
    def update_order_status(order_id):
        order = db.session.get(Order, order_id)
        if not order:
            return jsonify({"error": "Order not found."}), 404

        if order.is_locked:
            return jsonify({"error": "Cannot update a locked order from a closed bill."}), 400

        data = request.get_json(silent=True) or {}
        new_status = data.get("status")

        expected_next = ALLOWED_TRANSITIONS.get(order.status)
        if not expected_next or new_status != expected_next:
            return (
                jsonify(
                    {
                        "error": f"Invalid status transition from '{order.status}' to '{new_status}'."
                    }
                ),
                400,
            )

        order.status = new_status
        db.session.commit()
        return (
            jsonify(
                {
                    "message": "Order status updated.",
                    "order_id": order.id,
                    "status": order.status,
                }
            ),
            200,
        )

    # --- US-06 & US-07: Cashier POS Dashboard & Billing APIs ---
    @app.route("/pos")
    @role_required("Cashier")
    def pos_dashboard():
        return render_template("pos.html", staff_name=session.get("staff_name"))

    @app.route("/api/pos/bills", methods=["GET"])
    @role_required("Cashier")
    def get_open_bills():
        open_bills = (
            Bill.query.filter_by(status="Open")
            .order_by(Bill.open_time.asc(), Bill.id.asc())
            .all()
        )
        result = []
        for bill in open_bills:
            orders_data = []
            for o in bill.orders:
                orders_data.append(
                    {
                        "id": o.id,
                        "order_time": o.order_time.strftime("%H:%M:%S"),
                        "status": o.status,
                        "is_locked": o.is_locked,
                        "order_total": o.calculate_total(),
                        "items": [
                            {
                                "name": oi.menu_item.name,
                                "quantity": oi.quantity,
                                "unit_price": oi.menu_item.price,
                                "subtotal": oi.get_subtotal(),
                                "note": oi.note or "",
                            }
                            for oi in o.items
                        ],
                    }
                )
            result.append(
                {
                    "id": bill.id,
                    "table_number": bill.table.table_number,
                    "open_time": bill.open_time.strftime("%H:%M:%S"),
                    "status": bill.status,
                    "total": bill.calculate_total(),
                    "orders": orders_data,
                }
            )
        return jsonify({"bills": result}), 200

    @app.route("/api/bills/<int:bill_id>/close", methods=["POST"])
    @role_required("Cashier")
    def close_bill(bill_id):
        bill = db.session.get(Bill, bill_id)
        if not bill:
            return jsonify({"error": "Bill not found."}), 404

        if bill.status == "Closed":
            return jsonify({"error": "Bill is already closed."}), 400

        for order in bill.orders:
            order.is_locked = True

        bill.status = "Closed"
        bill.close_time = datetime.now(timezone.utc)
        total = bill.calculate_total()
        db.session.commit()

        return (
            jsonify(
                {
                    "message": "Bill closed and orders locked.",
                    "bill_id": bill.id,
                    "table_number": bill.table.table_number,
                    "status": bill.status,
                    "total": total,
                }
            ),
            200,
        )

    # --- US-08: Admin Menu Management (CRUD) ---
    @app.route("/admin")
    @role_required("Admin")
    def admin_dashboard():
        return render_template("admin.html", staff_name=session.get("staff_name"))

    @app.route("/api/admin/menu", methods=["GET"])
    @role_required("Admin")
    def admin_list_menu():
        items = MenuItem.query.order_by(MenuItem.category, MenuItem.id).all()
        return jsonify({"items": [item.to_dict() for item in items]}), 200

    @app.route("/api/admin/menu", methods=["POST"])
    @role_required("Admin")
    def admin_create_menu_item():
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "")).strip()
        category = str(data.get("category", "")).strip()
        price = data.get("price")

        if not name or not category:
            return jsonify({"error": "Name and category are required."}), 400

        try:
            price = float(price)
        except (TypeError, ValueError):
            return jsonify({"error": "Valid numeric price is required."}), 400

        if price <= 0:
            return jsonify({"error": "Price must be greater than zero."}), 400

        item = MenuItem(name=name, category=category, price=round(price, 2))
        db.session.add(item)
        db.session.commit()
        return jsonify({"message": "Menu item created.", "item": item.to_dict()}), 201

    @app.route("/api/admin/menu/<int:item_id>", methods=["PUT"])
    @role_required("Admin")
    def admin_update_menu_item(item_id):
        item = db.session.get(MenuItem, item_id)
        if not item:
            return jsonify({"error": "Menu item not found."}), 404

        data = request.get_json(silent=True) or {}
        if "name" in data:
            name = str(data["name"]).strip()
            if not name:
                return jsonify({"error": "Name cannot be empty."}), 400
            item.name = name

        if "category" in data:
            category = str(data["category"]).strip()
            if not category:
                return jsonify({"error": "Category cannot be empty."}), 400
            item.category = category

        if "price" in data:
            try:
                price = float(data["price"])
            except (TypeError, ValueError):
                return jsonify({"error": "Valid numeric price is required."}), 400
            if price <= 0:
                return jsonify({"error": "Price must be greater than zero."}), 400
            item.price = round(price, 2)

        db.session.commit()
        return jsonify({"message": "Menu item updated.", "item": item.to_dict()}), 200

    @app.route("/api/admin/menu/<int:item_id>", methods=["DELETE"])
    @role_required("Admin")
    def admin_delete_menu_item(item_id):
        item = db.session.get(MenuItem, item_id)
        if not item:
            return jsonify({"error": "Menu item not found."}), 404

        if OrderItem.query.filter_by(menu_item_id=item.id).first():
            return jsonify({"error": "This item has orders and cannot be deleted."}), 400

        db.session.delete(item)
        db.session.commit()
        return jsonify({"message": "Menu item deleted."}), 200

    # --- US-09: Admin Table Management & Printable QR Codes ---
    @app.route("/api/admin/tables", methods=["GET"])
    @role_required("Admin")
    def admin_list_tables():
        tables = Table.query.order_by(Table.table_number.asc()).all()
        return (
            jsonify(
                {
                    "tables": [
                        {
                            "id": t.id,
                            "table_number": t.table_number,
                            "menu_url": url_for(
                                "customer_menu",
                                table_number=t.table_number,
                                _external=True,
                            ),
                        }
                        for t in tables
                    ]
                }
            ),
            200,
        )

    @app.route("/api/admin/tables", methods=["POST"])
    @role_required("Admin")
    def admin_create_table():
        data = request.get_json(silent=True) or {}
        table_number = data.get("table_number")

        if not isinstance(table_number, int) or table_number <= 0:
            return jsonify({"error": "table_number must be a positive integer."}), 400

        existing = Table.query.filter_by(table_number=table_number).first()
        if existing:
            return jsonify({"error": f"Table #{table_number} already exists."}), 409

        table = Table(table_number=table_number)
        db.session.add(table)
        db.session.commit()
        return (
            jsonify(
                {
                    "message": "Table created.",
                    "table": {"id": table.id, "table_number": table.table_number},
                }
            ),
            201,
        )

    @app.route("/api/admin/tables/<int:table_id>", methods=["DELETE"])
    @role_required("Admin")
    def admin_delete_table(table_id):
        table = db.session.get(Table, table_id)
        if not table:
            return jsonify({"error": "Table not found."}), 404

        open_bill = Bill.query.filter_by(table_id=table.id, status="Open").first()
        if open_bill:
            return jsonify({"error": "Cannot delete a table with an open bill."}), 400

        has_history = (
            Bill.query.filter_by(table_id=table.id).first()
            or Order.query.filter_by(table_id=table.id).first()
        )
        if has_history:
            return jsonify({"error": "This table has billing history and cannot be deleted."}), 400

        db.session.delete(table)
        db.session.commit()
        return jsonify({"message": "Table deleted."}), 200

    @app.route("/admin/qr")
    @role_required("Admin")
    def admin_qr_print():
        tables = Table.query.order_by(Table.table_number.asc()).all()
        table_links = [
            {
                "table_number": t.table_number,
                "url": url_for("customer_menu", table_number=t.table_number, _external=True),
            }
            for t in tables
        ]
        return render_template("qr_print.html", table_links=table_links)

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)