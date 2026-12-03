# AeroWings — Airline Reservation & Flight Operations Web App

A full-stack airline reservation, web check-in, and flight operations management web application built with **Python**, **Flask**, **Flask-SQLAlchemy**, **SQLite**, and **Tailwind CSS**.

---

## Key Features

- **Flight Search & Discovery** (`/` & `/flights/search`): Browse popular routes and search scheduled flight instances by origin and destination airports.
- **4-Step Passenger Booking Flow**:
  1. **Passenger Details & Fare Selection** (`/booking/passenger/<flight_id>`): Collects traveler info, passport details, contact info, and fare tier selection.
  2. **Interactive Cabin Seat Map** (`/booking/seat/<flight_id>`): Displays aircraft-specific seat layouts (`Business` and `Economy`) with live availability checked against existing `SeatReservation` records.
  3. **Ancillary Add-Ons** (`/booking/addons/<flight_id>`): Optional in-flight meals and extra baggage tiers.
  4. **Checkout & E-Ticket Issuance** (`/booking/checkout/<flight_id>`): Calculates base fare, seat fee, add-ons, and taxes; records a simulated `PaymentTransaction`; and issues a unique 6-character **PNR** and ticket number (`214-...`).
- **Manage Booking (PNR)** (`/booking/manage`): Look up reservations by PNR code and cancel bookings.
- **Web Check-In & Digital Boarding Pass** (`/checkin`, `/checkin/boarding-pass/<pnr>`): Validate confirmed PNRs, create `WebCheckin` records, and generate a printable digital boarding pass with a barcode hash.
- **Admin Operations Portal** (`/admin`): Operations dashboard displaying flight counts, total bookings, passenger counts, revenue metrics, flight creation/management CRUD, fleet overview, and passenger/booking tables.

---

## Tech Stack

- **Backend:** Python, Flask (`3.0.3`), Flask-SQLAlchemy (`3.1.1`), Werkzeug (`3.0.3`)
- **Database:** SQLite (`aerowings.db`) with normalized relational models across 8 domain modules
- **Frontend:** Jinja2 Templates, Tailwind CSS (CDN), FontAwesome Icons, Vanilla JavaScript, Custom CSS (`style.css`, `print.css`)

---

## Project Structure

```text
.
├── app.py                  # Flask application factory & blueprint registration
├── config.py               # App configuration and SQLite URI
├── seed_data.py            # Database schema creation and realistic sample data seeder
├── requirements.txt        # Python dependencies
├── blueprints/
│   ├── __init__.py
│   ├── flights.py          # Home page & flight search routes
│   ├── bookings.py         # 4-step booking flow, PNR management & cancellation
│   ├── checkin.py          # Web check-in & digital boarding pass routes
│   └── admin.py            # Admin dashboard, flights CRUD, fleet & bookings views
├── models/
│   ├── __init__.py         # SQLAlchemy instance & model exports
│   ├── geo.py              # Countries, cities, airports, terminals, gates, routes
│   ├── fleet.py            # Manufacturers, aircraft models, fleet, cabin & seat configs
│   ├── operations.py       # Flight masters, schedules, instances, layovers & status logs
│   ├── pricing.py          # Fare types, rules, flight pricing, seasonal & promo codes
│   ├── bookings.py         # Bookings, passengers, reservations, seats & audit logs
│   ├── ancillaries.py      # In-flight meals, baggage tiers & travel insurance
│   ├── checkin.py          # Web check-in, boarding passes, baggage tags & claims
│   └── users.py            # Roles, users, loyalty programs, payments & refunds
├── templates/              # Jinja2 HTML templates (flights, bookings, checkin, admin)
└── static/
    ├── css/                # Custom styles and boarding pass print stylesheet
    └── js/                 # Search, seat map, and booking client scripts
```

---

## Local Setup

1. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux
   source .venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize and seed the SQLite database** (creates tables and seeds airports, routes, Boeing 777-300ER / Airbus A320neo fleet, seat maps, flights, and fares if empty):
   ```bash
   python seed_data.py
   ```

4. **Run the Flask development server**:
   ```bash
   python app.py
   ```

5. **Open in your browser**:
   Navigate to `http://127.0.0.1:5000` (and `/admin` for the Admin Operations Portal).
