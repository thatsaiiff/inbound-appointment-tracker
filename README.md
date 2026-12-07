# Inbound Appointment Tracker

A small portfolio project for monitoring inbound appointments across 6 fictional vendors and 3 fictional facilities. Every appointment, vendor and location is synthetic. This project is not affiliated with Amazon and does not represent its processes or data.

## What to open

- [Excel workbook](outputs/Inbound_Appointment_Tracker.xlsx): vendor dashboard, filterable appointment table and configurable snapshot.
- [CSV sample](outputs/appointments.csv): 120 deterministic appointments.
- [SQLite database](outputs/appointments.sqlite) and [vendor report query](sql/vendor_summary.sql): independently query the same data.

The dashboard flags late check-ins and overdue open appointments by vendor. Open rows show an example exception reason when overdue in the shipped snapshot. The Excel summary uses COUNTIF/COUNTIFS formulas, not a native PivotTable. To make a PivotTable in Excel, select the InboundAppointments table and choose Insert → PivotTable. Put Vendor ID in Rows, Classification in Columns and Appointment ID in Values as Count.

## Rebuild and run

```bash
python -m pip install -r requirements.txt
python build.py
python -m unittest discover -v
```

Requires Python 3.10+ and SQLite 3.38+ (bundled with recent Python versions). To run SQL directly using SQLite CLI:

```bash
sqlite3 -header -column outputs/appointments.sqlite < sql/vendor_summary.sql
```

From Python, query the classified view to triage exceptions, e.g.:
```sql
SELECT appointment_id, vendor_name, site, scheduled_at, classification, exception_reason
FROM classified
WHERE classification IN ('Late arrival', 'Overdue open')
ORDER BY scheduled_at;
```

## Reporting rules

- All times are interpreted as IST wall-clock values. The demo uses a fixed snapshot at 18:00 IST on 7 December 2026 and a 15-minute grace window. Excel inputs are on Settings; SQLite inputs are in report_config.
- An arrival exactly at the grace-period cutoff is on time; any later arrival is late. The same strict cutoff distinguishes an overdue open appointment from an appointment not yet due. Cancelled appointments are never overdue.
- On-time percentage = on-time arrivals ÷ all arrivals. Open and cancelled appointments are excluded. If there are no arrivals, the rate is blank.
- The sample is a snapshot, not an event history. Changing the snapshot does not reconstruct status or exception history. Changing Settings in Excel does not change the SQLite file.

