PRAGMA foreign_keys=ON;
CREATE TABLE vendors(vendor_id TEXT PRIMARY KEY,vendor_name TEXT NOT NULL);
CREATE TABLE report_config(id INTEGER PRIMARY KEY CHECK(id=1), as_of TEXT NOT NULL, grace_minutes INTEGER NOT NULL CHECK(grace_minutes >= 0));
CREATE TABLE appointments(
 appointment_id TEXT PRIMARY KEY,
 vendor_id TEXT NOT NULL REFERENCES vendors(vendor_id),
 site TEXT NOT NULL, scheduled_at TEXT NOT NULL, arrived_at TEXT,
 status TEXT NOT NULL CHECK(status IN ('ARRIVED','OPEN','CANCELLED')),
 exception_reason TEXT,
 CHECK((status='ARRIVED') = (arrived_at IS NOT NULL))
);
CREATE VIEW classified AS
SELECT a.*,v.vendor_name,
 CASE WHEN a.status='CANCELLED' THEN 'Cancelled'
 WHEN a.status='ARRIVED' AND unixepoch(a.arrived_at)<=unixepoch(c.as_of)
 THEN CASE WHEN unixepoch(a.arrived_at)>unixepoch(a.scheduled_at)+c.grace_minutes*60 THEN 'Late arrival' ELSE 'On-time arrival' END
 WHEN unixepoch(c.as_of)>unixepoch(a.scheduled_at)+c.grace_minutes*60 THEN 'Overdue open'
 ELSE 'Open not due' END AS classification
FROM appointments a JOIN vendors v USING(vendor_id) CROSS JOIN report_config c;
