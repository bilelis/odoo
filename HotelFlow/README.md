# HotelFlow — Hotel Reservation Management System

HotelFlow is a local desktop hotel reservation management application built with **Python**, **SQLite (`sqlite3`)**, and **PySide6** with Qt Designer `.ui` views.

## Features (MVP Scope)

- **Dashboard**: Live SQLite KPI cards for total rooms, available rooms, occupied rooms, total reservations, today's check-ins, and today's check-outs, plus today's scheduled activity table.
- **Room Management**: Create, edit, search, filter by type (`Single`, `Double`, `Suite`), track status (`Available`, `Occupied`, `Maintenance`), and safely delete unreferenced rooms.
- **Guest Management**: Create, edit, and search guests by name, email, phone, or identity number, and view each guest's reservation history.
- **Reservation Management**: Create and edit reservations, confirm, check in, check out, cancel bookings, view full details, search, and filter by status (`Pending`, `Confirmed`, `Checked In`, `Completed`, `Cancelled`).

## Core Business Rules & Data Integrity

- **Date Validation**: Dates follow `YYYY-MM-DD`, and `check_out_date` must be strictly later than `check_in_date`.
- **Capacity Enforcement**: `number_of_guests` cannot exceed the selected room's `capacity`.
- **Conflict Prevention**: Blocking reservations (`Pending`, `Confirmed`, `Checked In`) cannot overlap on the same room (`new_check_in < existing_check_out AND new_check_out > existing_check_in`). `Cancelled` and `Completed` reservations do not block availability, and same-day check-out/check-in turnover is permitted.
- **Price Snapshot**: Each reservation saves the room's `price_per_night` at booking time, automatically computes `total_nights`, and calculates `total_price = total_nights * price_per_night`. Changing a room's price later does not alter existing bookings.
- **SQLite Protection**: Enforces `PRAGMA foreign_keys = ON`, parameterized queries, `CHECK` constraints, `ON DELETE RESTRICT` foreign keys, indexes for fast filtering, and `BEGIN IMMEDIATE` write transactions.

## Project Structure

```text
HotelFlow/
├── main.py
├── requirements.txt
├── README.md
├── database/
│   ├── connection.py
│   ├── database.sql
│   └── hotelflow.db
├── models/
│   ├── room.py
│   ├── guest.py
│   └── reservation.py
├── services/
│   ├── dashboard_service.py
│   ├── room_service.py
│   ├── guest_service.py
│   └── reservation_service.py
├── controllers/
│   ├── dashboard_controller.py
│   ├── room_controller.py
│   ├── guest_controller.py
│   └── reservation_controller.py
├── views/
│   ├── dashboard.ui
│   ├── rooms.ui
│   ├── guests.ui
│   └── reservations.ui
├── assets/
│   └── icons/
└── tests/
    ├── test_rooms.py
    ├── test_guests.py
    └── test_reservations.py
```

## Installation & Setup

### 1. Create and activate a virtual environment (Windows PowerShell)

```powershell
cd HotelFlow
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Initialize the SQLite database (optional — `main.py` also initializes automatically)

```powershell
python -m database.connection
```

## Running the Application

```powershell
python main.py
```

## Running Automated Tests

```powershell
python -m unittest discover -s tests -v
```
