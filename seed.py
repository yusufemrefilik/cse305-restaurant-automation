# Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
# Student No(s)#: 231805069, 231805058, 231805077
# General Comments: CSE305 Software Engineering - Initial Seed Data for Tables, Menu, and Staff

from models import db, Table, MenuItem, Staff


def seed_initial_data():
    if Table.query.first() is None:
        tables = [Table(table_number=i) for i in range(1, 11)]
        db.session.add_all(tables)

    if MenuItem.query.first() is None:
        menu_items = [
            MenuItem(name="Mercimek Çorbası", price=90.0, category="Starters"),
            MenuItem(name="Sigara Böreği", price=120.0, category="Starters"),
            MenuItem(name="Izgara Köfte", price=310.0, category="Main Courses"),
            MenuItem(name="Tavuk Şiş", price=280.0, category="Main Courses"),
            MenuItem(name="Karışık Pide", price=295.0, category="Main Courses"),
            MenuItem(name="Künefe", price=160.0, category="Desserts"),
            MenuItem(name="Sütlaç", price=110.0, category="Desserts"),
            MenuItem(name="Ayran", price=45.0, category="Drinks"),
            MenuItem(name="Kola", price=65.0, category="Drinks"),
            MenuItem(name="Çay", price=25.0, category="Drinks"),
        ]
        db.session.add_all(menu_items)

    if Staff.query.first() is None:
        staff_members = [
            Staff(name="Ahmet Usta", username="chef", password="123", role="Chef"),
            Staff(name="Ayşe Kaya", username="cashier", password="123", role="Cashier"),
            Staff(name="Yusuf Emre", username="admin", password="123", role="Admin"),
        ]
        db.session.add_all(staff_members)

    db.session.commit()
