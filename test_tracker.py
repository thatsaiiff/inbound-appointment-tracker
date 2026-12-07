import sqlite3, unittest
from datetime import datetime, timedelta
from pathlib import Path
from build import ROOT, OUT, seed, build, AS_OF, FMT

class TrackerTest(unittest.TestCase):
    def test_boundary_and_exclusions(self):
        with sqlite3.connect(":memory:") as db:
            db.executescript((ROOT/"sql/schema.sql").read_text())
            db.execute("INSERT INTO vendors VALUES ('V01','Test')")
            db.execute("INSERT INTO report_config VALUES (1,'2026-12-07 12:00',15)")
            db.executemany("INSERT INTO appointments VALUES (?,?,?,?,?,?,?)", [
                ("at","V01","FC","2026-12-07 10:00","2026-12-07 10:15","ARRIVED",None),
                ("late","V01","FC","2026-12-07 10:00","2026-12-07 10:16","ARRIVED","Delay"),
                ("open","V01","FC","2026-12-07 11:00",None,"OPEN","No check-in"),
                ("cutoff","V01","FC","2026-12-07 11:45",None,"OPEN",None),
                ("future","V01","FC","2026-12-07 14:00",None,"OPEN",None),
                ("cancel","V01","FC","2026-12-07 08:00",None,"CANCELLED",None),
            ])
            got=dict(db.execute("SELECT appointment_id,classification FROM classified"))
            self.assertEqual(got,{"at":"On-time arrival","late":"Late arrival","open":"Overdue open","cutoff":"Open not due","future":"Open not due","cancel":"Cancelled"})
            self.assertEqual(db.execute((ROOT/"sql/vendor_summary.sql").read_text()).fetchone()[2:],(6,2,1,1,0.5))
    def test_sample_reproducibility_and_integrity(self):
        rows=seed()
        self.assertEqual(rows,seed())
        self.assertEqual(len(rows),120)
        self.assertEqual(len({x[0] for x in rows}),120)
        self.assertTrue(all(x[4] is None or datetime.strptime(x[4],FMT)<=AS_OF for x in rows))
        build()
        with sqlite3.connect(OUT/"appointments.sqlite") as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(),[])
            report=db.execute((ROOT/"sql/vendor_summary.sql").read_text()).fetchall()
            self.assertEqual(sum(r[2] for r in report),120)

if __name__ == "__main__":
    unittest.main()
