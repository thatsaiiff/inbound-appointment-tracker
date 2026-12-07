# Inbound appointment tracker

Use the browser dashboard or Excel workbook to find inbound shipments that missed their appointments and still need follow-up. The sample has 120 appointments across six fictional vendors and three sites. No Amazon or customer records are used.

![Demo: Find Dune's overdue appointments, filter the rows, and choose a follow-up for A0094](assets/demo.gif)

## Try it

In the [live browser dashboard](https://inbound-appointment-tracker.vercel.app/), filter to **Dune (V04)** and **Overdue open** to see the same six appointments. To run the dashboard locally, start `python -m http.server --directory public` from the repository root.

1. Open the [Excel workbook](outputs/Inbound_Appointment_Tracker.xlsx) and go to **Dashboard**. In the sample, Dune has six overdue appointments, the most of any vendor.
2. Go to **Appointments**. Filter **Vendor ID** to `V04` and **Classification** to **Overdue open**. Find `A0094` at `FC-A`. Its scheduled time was 3 Dec at 14:00 IST and the sample says **No check-in**.
3. In a real shift, confirm the carrier's status. If they missed the appointment, check with the site for a new dock slot. The workbook flags the exception; it does not contact anyone or rebook shipments.

## Dock scheduling practice

Open the [Dock Scheduling Lab](https://inbound-appointment-tracker.vercel.app/dock-lab.html). Review the shipment’s facility, dock type, estimated time of arrival (ETA), unloading duration, paperwork and finish-by cutoff before picking a slot. All eight slots and four requests are fictional and act only within the browser tab.

| Case | Try this | What to learn |
|---|---|---|
| TR-101: new inbound request | Book A1 (09:30 at FC-A). Try A2 first to see the double-booking guard. | A request is not a confirmed appointment; check availability and fit first. |
| TR-102: carrier running late | Try blocked A3, then rebook to A4 (11:30). | A2 remains booked until a valid replacement is recorded. A successful rebook frees A2. |
| TR-103: missing paperwork | Try A5, then hold for missing paperwork. | A compatible time does not override missing documents. Ask the vendor for the missing paperwork and recheck capacity. |
| TR-104: no suitable capacity | Try short A6 or late A7, then hold for no suitable capacity. | Escalate to the site scheduler. Do not promise an unapproved facility or dispatch an unnecessary trip. |

After a successful decision, read the decision log. On a real shift, only confirm the slot after agreement with the appropriate site and carrier contacts. The lab does not send messages, book real freight, estimate savings, or represent Amazon’s process.

Run locally from the repository root: `python -m http.server --directory public`, then visit `http://localhost:8000/dock-lab.html`. Run the dependency-free scheduling tests with `node --test tests/dock-lab.test.cjs`.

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
