# Inbound appointment tracker

Use the browser dashboard or Excel workbook to find inbound shipments that missed their appointments and still need follow-up. The sample has 120 appointments across six fictional vendors and three sites. No Amazon or customer records are used.

![Demo: Find Dune's overdue appointments, filter the rows, and choose a follow-up for A0094](assets/demo.gif)

## Try it

In the [live browser dashboard](https://inbound-appointment-tracker.vercel.app/), filter to **Dune (V04)** and **Overdue open** to see the same six appointments. To run the dashboard locally, start `python -m http.server --directory public` from the repository root.

1. Open the [Excel workbook](outputs/Inbound_Appointment_Tracker.xlsx) and go to **Dashboard**. In the sample, Dune has six overdue appointments, the most of any vendor.
2. Go to **Appointments**. Filter **Vendor ID** to `V04` and **Classification** to **Overdue open**. Find `A0094` at `FC-A`. Its scheduled time was 3 Dec at 14:00 IST and the sample says **No check-in**.
3. In a real shift, confirm the carrier's status. If they missed the appointment, check with the site for a new dock slot. The workbook flags the exception; it does not contact anyone or rebook shipments.

## How the counts work

- **Late arrival:** An actual check-in more than 15 minutes after the scheduled time.
- **Overdue open:** Still open and more than 15 minutes past the scheduled time, with no check-in. Cancelled appointments are excluded.
- **On-time rate:** On-time arrivals divided by all arrivals. Open and cancelled rows do not count.

Both reports use the same sample snapshot: 7 Dec 2026, 18:00 IST. In Excel, change the snapshot or grace period on **Settings**. In SQLite, edit `report_config`. Changing one does not update the other. The sample is a snapshot, not a status history.

## Run it locally

Requires Python 3.10+ and SQLite 3.38+.

```sh
python -m pip install -r requirements.txt
python build.py
python web/build.py
python -m unittest discover -v
```

The build creates the [sample CSV](outputs/appointments.csv), [SQLite database](outputs/appointments.sqlite), and Excel workbook. Run the [vendor summary SQL](sql/vendor_summary.sql) against the database:

```sh
sqlite3 -header -column outputs/appointments.sqlite < sql/vendor_summary.sql
```
