# Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
# Student No(s)#: 231805069, 231805058, 231805077
# General Comments: CSE305 Software Engineering - Sprint 2 Seed Data (52 items, updated prices & hashed passwords)

from models import db, Table, MenuItem, Staff


def seed_initial_data():
    if Table.query.first() is None:
        tables = [Table(table_number=i) for i in range(1, 13)]
        db.session.add_all(tables)

    if MenuItem.query.first() is None:
        menu_items = [
            # --- Starters & Soups ---
            MenuItem(name="Mercimek Çorbası", price=140.0, category="Starters & Soups"),
            MenuItem(name="Ezogelin Çorbası", price=140.0, category="Starters & Soups"),
            MenuItem(name="Yayla Çorbası", price=140.0, category="Starters & Soups"),
            MenuItem(name="Kelle Paça Çorbası", price=240.0, category="Starters & Soups"),
            MenuItem(name="Sigara Böreği (5 Adet)", price=180.0, category="Starters & Soups"),
            MenuItem(name="Paçanga Böreği (2 Adet)", price=230.0, category="Starters & Soups"),
            MenuItem(name="İçli Köfte (2 Adet)", price=250.0, category="Starters & Soups"),
            MenuItem(name="Patates Kızartması", price=170.0, category="Starters & Soups"),

            # --- Salads & Mezes ---
            MenuItem(name="Çoban Salata", price=150.0, category="Salads & Mezes"),
            MenuItem(name="Mevsim Salata", price=140.0, category="Salads & Mezes"),
            MenuItem(name="Gavurdağı Salatası", price=200.0, category="Salads & Mezes"),
            MenuItem(name="Sezar Salata (Tavuklu)", price=330.0, category="Salads & Mezes"),
            MenuItem(name="Humus", price=170.0, category="Salads & Mezes"),
            MenuItem(name="Haydari", price=140.0, category="Salads & Mezes"),
            MenuItem(name="Acılı Ezme", price=140.0, category="Salads & Mezes"),

            # --- Kebabs & Grills ---
            MenuItem(name="Adana Kebap", price=510.0, category="Kebabs & Grills"),
            MenuItem(name="Urfa Kebap", price=510.0, category="Kebabs & Grills"),
            MenuItem(name="Izgara Köfte", price=470.0, category="Kebabs & Grills"),
            MenuItem(name="Kaşarlı Köfte", price=500.0, category="Kebabs & Grills"),
            MenuItem(name="Tavuk Şiş", price=420.0, category="Kebabs & Grills"),
            MenuItem(name="Tavuk Kanat Izgara", price=440.0, category="Kebabs & Grills"),
            MenuItem(name="Kuzu Şiş", price=590.0, category="Kebabs & Grills"),
            MenuItem(name="Beyti Sarma", price=570.0, category="Kebabs & Grills"),
            MenuItem(name="Karışık Izgara Tabağı", price=740.0, category="Kebabs & Grills"),

            # --- Main Courses & Oven ---
            MenuItem(name="İskender Kebap", price=590.0, category="Main Courses & Oven"),
            MenuItem(name="Ali Nazik (Kıymalı)", price=560.0, category="Main Courses & Oven"),
            MenuItem(name="Hünkar Beğendi", price=580.0, category="Main Courses & Oven"),
            MenuItem(name="Et Sote (Güveçte)", price=540.0, category="Main Courses & Oven"),
            MenuItem(name="Tavuk Sote (Güveçte)", price=430.0, category="Main Courses & Oven"),
            MenuItem(name="Kuru Fasulye & Pilav", price=320.0, category="Main Courses & Oven"),
            MenuItem(name="Lahmacun (2 Adet)", price=290.0, category="Main Courses & Oven"),
            MenuItem(name="Kıymalı Pide", price=390.0, category="Main Courses & Oven"),
            MenuItem(name="Kaşarlı Pide", price=380.0, category="Main Courses & Oven"),
            MenuItem(name="Kuşbaşılı Kaşarlı Pide", price=470.0, category="Main Courses & Oven"),
            MenuItem(name="Karışık Pide", price=440.0, category="Main Courses & Oven"),
            MenuItem(name="Kopernik Pizza", price=420.0, category="Main Courses & Oven"),

            # --- Desserts ---
            MenuItem(name="Antep Fıstıklı Künefe", price=260.0, category="Desserts"),
            MenuItem(name="Fırın Sütlaç", price=170.0, category="Desserts"),
            MenuItem(name="Fıstıklı Baklava (3 Dilim)", price=290.0, category="Desserts"),
            MenuItem(name="Trileçe (Karamelli)", price=200.0, category="Desserts"),
            MenuItem(name="Kazandibi", price=180.0, category="Desserts"),
            MenuItem(name="Katmer (Kaymaklı)", price=320.0, category="Desserts"),

            # --- Drinks ---
            MenuItem(name="Yayık Ayran", price=80.0, category="Drinks"),
            MenuItem(name="Kapalı Ayran", price=60.0, category="Drinks"),
            MenuItem(name="Coca-Cola (330 ml)", price=100.0, category="Drinks"),
            MenuItem(name="Fanta (330 ml)", price=100.0, category="Drinks"),
            MenuItem(name="Sprite (330 ml)", price=100.0, category="Drinks"),
            MenuItem(name="Şalgam Suyu (Acılı / Acısız)", price=80.0, category="Drinks"),
            MenuItem(name="Ice Tea (Şeftali / Limon)", price=100.0, category="Drinks"),
            MenuItem(name="Soda (Sade / Limonlu)", price=60.0, category="Drinks"),
            MenuItem(name="Su (0.5 L)", price=30.0, category="Drinks"),
            MenuItem(name="Demleme Çay", price=40.0, category="Drinks"),
            MenuItem(name="Türk Kahvesi", price=110.0, category="Drinks"),
        ]
        db.session.add_all(menu_items)

    if Staff.query.first() is None:
        chef = Staff(name="Ahmet Usta", username="chef", role="Chef")
        chef.set_password("123")
        cashier = Staff(name="Ayşe Kaya", username="cashier", role="Cashier")
        cashier.set_password("123")
        admin = Staff(name="Yusuf Emre", username="admin", role="Admin")
        admin.set_password("123")
        db.session.add_all([chef, cashier, admin])

    db.session.commit()
