# Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
# Student No(s)#: 231805069, 231805058, 231805077
# General Comments: CSE305 Software Engineering - Sprint 1 Flask Application & REST APIs

import os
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
from models import db, Table, MenuItem, Order, OrderItem, Staff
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

    # --- Role-Based Access Control Decorator (T4.1 Shared Foundation) ---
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

    # --- T4.1: Staff Login & Logout ---
    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = None
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()
            staff = Staff.query.filter_by(username=username, password=password).first()
            if staff:
                session["staff_id"] = staff.id
                session["staff_name"] = staff.name
                session["role"] = staff.role
                if staff.role == "Chef":
                    return redirect(url_for("kds_dashboard"))
                return redirect(url_for("index"))
            error = "Invalid username or password."
        return render_template("login.html", error=error)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    # --- US-01 (T1.2): Customer Categorized Digital Menu ---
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

        items = MenuItem.query.order_by(MenuItem.category, MenuItem.id).all()
        categorized_menu = {}
        for item in items:
            categorized_menu.setdefault(item.category, []).append(item)

        return render_template(
            "menu.html",
            table=table,
            categorized_menu=categorized_menu,
        )

    # --- US-02 (T2.3 & T2.4): Submit Customer Order ---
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

        order = Order(table_id=table.id, status="Confirmed")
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
                    "table_number": table.table_number,
                    "status": order.status,
                }
            ),
            201,
        )

    # --- US-04 (T4.2 & T4.3): KDS Dashboard & Active Orders API ---
    @app.route("/kds")
    @role_required("Chef")
    def kds_dashboard():
        return render_template("kds.html", staff_name=session.get("staff_name"))

    @app.route("/api/kds/orders", methods=["GET"])
    @role_required("Chef")
    def get_kds_orders():
        active_orders = (
            Order.query.filter(Order.status.in_(["Confirmed", "Preparing"]))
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

    # --- US-05 (T5.1): Update Order Status ---
    @app.route("/api/orders/<int:order_id>/status", methods=["PATCH"])
    @role_required("Chef")
    def update_order_status(order_id):
        order = db.session.get(Order, order_id)
        if not order:
            return jsonify({"error": "Order not found."}), 404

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

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
