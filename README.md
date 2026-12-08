
<!--
Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
Student No(s)#: 231805069, 231805058, 231805077
General Comments: CSE305 Software Engineering - Assignment #3 (Sprint 1 Working Increment)
-->

# Restaurant Automation System – Sprint 1 Increment

**Course:** CSE305 Software Engineering (Assoc. Prof. Fatih Soygazi)  
**Methodology:** Agile (Scrum) – Sprint 1 Working Increment (PSI 1)  
**Team Members:**
* Yusuf Emre Filik
* Halil Yenisu
* Halil Emre Karabıdak

## Implemented Sprint 1 Scope
* **US-01:** Categorized customer digital menu accessible via `/menu/<table_number>`.
* **US-02:** Client-side cart with item quantities, optional notes, validation, and order submission (`POST /api/orders`).
* **US-04:** Role-based staff authentication (`/login`) and real-time Kitchen Display System (`/kds`, `GET /api/kds/orders`).
* **US-05:** Order status workflow (`Confirmed -> Preparing -> Ready`) via `PATCH /api/orders/<order_id>/status`.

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
   * **Customer QR Menu:** Click any table button (or navigate directly to `/menu/1`).
   * **Chef KDS Login:** Username `chef`, Password `123`.

4. **Run Automated Unit & Integration Tests:**

       python -m pytest -v


## Troubleshooting

### PowerShell Execution Policy Error (Windows)

If activating the virtual environment fails because script execution is disabled, run:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

Then activate the virtual environment again:

    .\venv\Scripts\Activate.ps1

This change only applies to the current PowerShell session.
