# Vet Vibe – Veterinary Clinic Management

A desktop application for managing a veterinary clinic, built with **Python**, **PySide6 (Qt)** and **SQLite**.

## Features

- **Dashboard** – client and treatment counts, live clock, and today's appointments
- **Clients** – register, search, edit and delete pet/owner records (with date of birth)
- **Treatments** – record diagnosis, details, weight, age and cost; searchable global history
- **Schedule** – calendar view with appointments, status tracking (Scheduled / Completed / Cancelled)
- **Complaints** – register, view, resolve and delete customer complaints
- **GCE** – General Clinic Examination records with temperature colour-coding
- **Notifications** – bell button and toast messages for today's appointments and open complaints

Planned: Employees, Reports, Medicines and Inventory pages.

## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt` (`PySide6`, `qtawesome`)

## Getting Started

```bash
# Clone the repository
git clone https://github.com/BanakaYapa/VetClinic.git
cd VetClinic

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app (from the project root so assets load correctly)
python main.py
```

The SQLite database (`vet_clinic.db`) is created automatically on first run and is excluded from version control.

## Project Structure

```
├── main.py              # App entry point (theme + main window)
├── database.py          # DatabaseManager (SQLite schema and queries)
├── clear_data.py        # Utility: wipe all records from the database
├── ui/
│   ├── main_window.py   # Main window, navigation and page wiring
│   ├── sidebar.py       # Sidebar navigation
│   ├── dashboard.py     # Dashboard cards and today's activities
│   ├── views.py         # Client, treatment, complaint and GCE list views
│   ├── schedule_view.py # Calendar and appointment list
│   ├── *_form.py        # Add/edit dialogs
│   ├── custom_dialogs.py# Confirmation and record-detail dialogs
│   └── toast.py         # Toast notifications
├── assets/              # Logo and watermark images
└── verify_*.py          # Ad-hoc verification scripts
```

## Utilities

- `python clear_data.py` – removes all clinic data from `vet_clinic.db` (irreversible).

## License

No license specified yet.
