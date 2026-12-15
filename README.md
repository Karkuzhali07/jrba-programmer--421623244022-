# Vaigai Parcel Service (VPS)

A beginner-friendly Python command-line tool for validating parcel bookings, calculating parcel charges, and finding shortest routes between towns for the JRBA Section 2 Software Programmer assessment.

## Setup

Use Python 3.10 or newer. From the project folder, create and activate a virtual environment, then install the test dependency:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run the application

Run commands from the project folder:

```powershell
python vps.py summary data/bookings.csv
python vps.py export data/bookings.csv out/report.json
python vps.py route Tiruchirappalli Madurai
```

| Command | Purpose | Exit code |
|---|---|---|
| `python vps.py summary <bookings.csv>` | Show valid and rejected bookings, total charges, and service counts. | `0` on success; `1` if the input file is missing. |
| `python vps.py export <bookings.csv> <output.json>` | Write valid parcels and rejected-row details to JSON. | `0` on success; `1` if the input file is missing. |
| `python vps.py route <from> <to> [--roads <file>]` | Print the shortest route; uses `data/roads.csv` by default. | `0` when a route exists or no route exists; `1` for an unknown town or missing roads file. |

## Run tests

```powershell
python -m pytest -v
```
