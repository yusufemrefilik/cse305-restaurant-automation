<!--
Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
Student No(s)#: 231805069, 231805058, 231805077
General Comments: CSE305 Software Engineering - Assignment #4 (Sprint 1 & Sprint 2 Working Increment)
-->

# Restaurant Automation System – Sprint 1 & Sprint 2 Increment

**Course:** CSE305 Software Engineering (Assoc. Prof. Fatih Soygazi)  
**Methodology:** Agile (Scrum) – Construction Phase / Sprint 2 Working Increment (PSI 2, 42 Story Points Total)  
**Public Trello Board:** https://trello.com/b/uFwwMu47/cse305-restaurant-automation-system  
**Team Members:**
* Yusuf Emre Filik (231805069)
* Halil Yenisu (231805058)
* Halil Emre Karabıdak (231805077)

## Implemented Scope

### Sprint 1 (21 SP)
* **US-01:** Categorized customer digital menu accessible via `/menu/<table_number>` with logical category ordering (`Starters & Soups` -> `Salads & Mezes` -> `Kebabs & Grills` -> `Main Courses & Oven` -> `Desserts` -> `Drinks`).
* **US-02:** Client-side cart with item quantities, split lines for per-item notes (e.g., 1 normal + 1 no onion), category-specific note hints, validation, and order submission (`POST /api/orders`).
* **US-04:** Role-based staff authentication (`/login`) and real-time Kitchen Display System (`/kds`, `GET /api/kds/orders`) with 4-second auto-refresh.
* **US-05:** Order status workflow (`Confirmed -> Preparing -> Ready`) via `PATCH /api/orders/<order_id>/status`.

### Sprint 2 (21 SP)
* **US-06:** Cashier POS dashboard (`/pos`) displaying open table bills with auto-calculated totals (`GET /api/pos/bills`).
* **US-07:** Payment confirmation modal, bill closure, and order locking (`POST /api/bills/<bill_id>/close`). Subsequent orders automatically open a new bill.
* **US-08:** Admin panel (`/admin`) for menu item CRUD (`GET/POST/PUT/DELETE /api/admin/menu`) with instant reflection on customer menus.
* **US-03:** Live order status tracking on the customer menu screen with 4-second polling (`GET /api/tables/<table_number>/orders`).
* **US-09:** Admin table management (`GET/POST/DELETE /api/admin/tables`) with duplicate prevention and printable table QR codes (`/admin/qr`).

### Sprint 1 Retrospective Improvements Applied
* Staff passwords are hashed using `werkzeug.security` (`generate_password_hash` / `check_password_hash`).
* Customer notes are HTML-escaped in `static/kds.js` (and `menu.js`, `pos.js`, `admin.js`) to prevent XSS.
* Seed database expanded to **12 tables** and **52 menu items** across 6 categories.

## Tech Stack
* **Backend:** Python 3, Flask, Flask-SQLAlchemy, SQLite, Werkzeug Security
* **Frontend:** HTML5, CSS3, Vanilla JavaScript, QRCode.js
* **Testing:** Pytest (`tests/test_sprint1.py`, `tests/test_sprint2.py`)

## Setup & Run Instructions

1. **Create and activate a virtual environment:**

       python -m venv venv
       # Windows PowerShell:
       .\venv\Scripts\Activate.ps1
       # macOS / Linux:
       source venv/bin/activate

2. **Install dependencies:**

       pip install -r requirements.txt

3. **Run the Flask application:**

       python app.py

   Open `http://127.0.0.1:5000` in your browser.  
   The SQLite database (`restaurant.db`) is automatically created and seeded on first run.

   * **Customer QR Menu:** Click any table button (Table #1–#12) or navigate directly to `/menu/1`.
   * **Chef KDS Login (`/kds`):** Username `chef`, Password `123`.
   * **Cashier POS Login (`/pos`):** Username `cashier`, Password `123`.
   * **Admin Panel & QR Codes (`/admin`, `/admin/qr`):** Username `admin`, Password `123`.

   > **Note:** Because Flask sessions share browser cookies across tabs, open different staff roles (e.g., `/kds` and `/pos`) in separate browser profiles or an Incognito window when testing simultaneously.

4. **Run Automated Unit & Integration Tests:**

       python -m pytest -v

   Runs all **12 unit and integration tests** covering Sprint 1 and Sprint 2 acceptance criteria.

## Troubleshooting

### PowerShell Execution Policy Error (Windows)

If activating the virtual environment fails because script execution is disabled, run:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

Then activate the virtual environment again:

    .\venv\Scripts\Activate.ps1

This change only applies to the current PowerShell session.
