"""Generate the standalone dashboard from the tracker's existing SQLite output."""
import json
import sqlite3
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
database = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / 'outputs/appointments.sqlite'
with sqlite3.connect(f'{database.resolve().as_uri()}?mode=ro', uri=True) as db:
    db.row_factory = sqlite3.Row
    config = dict(db.execute('SELECT as_of, grace_minutes FROM report_config').fetchone())
    rows = [dict(row) for row in db.execute("""SELECT appointment_id,vendor_id,vendor_name,site,scheduled_at,
        arrived_at,classification,exception_reason FROM classified ORDER BY scheduled_at,appointment_id""")]
payload = json.dumps({'config':config,'rows':rows}, separators=(',', ':'), ensure_ascii=False).replace('<',r'\u003c')
html = (here / 'template.html').read_text()
output = here.parent / 'public/index.html'
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(html.replace('__TRACKER_DATA__', payload), encoding='utf-8')
