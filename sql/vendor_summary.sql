SELECT v.vendor_id,v.vendor_name,COUNT(c.appointment_id) AS total,
 SUM(CASE WHEN c.classification IN ('On-time arrival','Late arrival') THEN 1 ELSE 0 END) AS arrived,
 SUM(CASE WHEN c.classification='Late arrival' THEN 1 ELSE 0 END) AS late_arrivals,
 SUM(CASE WHEN c.classification='Overdue open' THEN 1 ELSE 0 END) AS overdue_open,
 1.0*SUM(CASE WHEN c.classification='On-time arrival' THEN 1 ELSE 0 END) /
 NULLIF(SUM(CASE WHEN c.classification IN ('On-time arrival','Late arrival') THEN 1 ELSE 0 END),0) AS on_time_rate
FROM vendors v LEFT JOIN classified c USING(vendor_id)
GROUP BY v.vendor_id,v.vendor_name ORDER BY v.vendor_id;
