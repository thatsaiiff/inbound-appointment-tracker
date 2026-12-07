#!/usr/bin/env python3
"""Deterministic synthetic inbound appointments: CSV, SQLite and Excel."""
import csv, random, sqlite3
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import xlsxwriter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
AS_OF = datetime(2026,12,7,18)
VENDORS = [("V01","Aster"),("V02","Birch"),("V03","Cedar"),("V04","Dune"),("V05","Elm"),("V06","Fern")]
FIELDS = ("appointment_id","vendor_id","site","scheduled_at","arrived_at","status","exception_reason")
FMT = "%Y-%m-%d %H:%M"

def seed():
    r=random.Random(10571474)
    rows=[]
    for i in range(120):
        scheduled = AS_OF.replace(hour=8) - timedelta(days=19-i//6) + timedelta(hours=2*(i%6))
        vid,_ = VENDORS[i%6]
        status = r.choices(["ARRIVED","OPEN","CANCELLED"],weights=[76,18,6])[0]
        actual = scheduled + timedelta(minutes=r.choice([-24,-7,0,8,15,16,28,45,90])) if status=="ARRIVED" else None
        if actual and actual > AS_OF: actual,status=None,"OPEN"
        exc = ""
        if status=="ARRIVED" and actual>scheduled+timedelta(minutes=15):
            exc = r.choice(["Traffic delay","Carrier delay","Dock congestion"])
        elif status=="OPEN" and AS_OF>scheduled+timedelta(minutes=15):
            exc = r.choice(["Carrier update pending","Appointment confirmation pending","No check-in"])
        rows.append((f"A{i+1:04}",vid,["FC-A","FC-B","FC-C"][(i//6+i)%3],
                     scheduled.strftime(FMT),actual.strftime(FMT) if actual else None,status,exc or None))
    return rows

def build():
    OUT.mkdir(exist_ok=True)
    rows=seed()
    with (OUT/"appointments.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(FIELDS);w.writerows(rows)
    db=OUT/"appointments.sqlite"
    db.unlink(missing_ok=True)
    with sqlite3.connect(db) as con:
        con.executescript((ROOT/"sql/schema.sql").read_text())
        con.executemany("INSERT INTO vendors VALUES (?,?)",VENDORS)
        con.execute("INSERT INTO report_config VALUES (1,?,15)",(AS_OF.strftime(FMT),))
        con.executemany("INSERT INTO appointments VALUES (?,?,?,?,?,?,?)",rows)
        classified=dict(con.execute("SELECT appointment_id, classification FROM classified"))
        summary=con.execute((ROOT/"sql/vendor_summary.sql").read_text()).fetchall()
    wb=xlsxwriter.Workbook(OUT/"Inbound_Appointment_Tracker.xlsx")
    title=wb.add_format({"bold":True,"font_size":19,"font_color":"#132B45"})
    head=wb.add_format({"bold":True,"bg_color":"#132B45","font_color":"white"})
    datefmt=wb.add_format({"num_format":"yyyy-mm-dd hh:mm"})
    percent=wb.add_format({"num_format":"0.0%"})
    wrap=wb.add_format({"text_wrap":True,"valign":"top"})
    alert=wb.add_format({"bg_color":"#FFE6DB","font_color":"#9A3412"})
    dash=wb.add_worksheet("Dashboard"); data=wb.add_worksheet("Appointments"); cfg=wb.add_worksheet("Settings")
    cfg.set_column("A:A",45);cfg.set_column("B:B",25)
    cfg.write_row("A1",["Setting","Value"],head);cfg.write("A2","Snapshot time (IST)");cfg.write_datetime("B2",AS_OF,datefmt)
    cfg.write("A3","Grace period (minutes)");cfg.write_number("B3",15)
    cfg.write("A5","All records and vendors are synthetic.")
    data.freeze_panes(1,0);data.set_column("A:C",13);data.set_column("D:E",21,datefmt);data.set_column("F:F",14)
    data.set_column("G:G",38);data.set_column("H:H",21)
    names=["Appointment ID","Vendor ID","Site","Scheduled IST","Arrived IST","Status","Exception reason","Classification"]
    for i,row in enumerate(rows,1):
        for col,val in enumerate(row):
            if val is None: continue
            if col in (3,4): data.write_datetime(i,col,datetime.strptime(val,FMT),datefmt)
            else: data.write(i,col,val)
        n=i+1
        formula=f'=IF(A{n}="","",IF(F{n}="CANCELLED","Cancelled",IF(AND(F{n}="ARRIVED",ISNUMBER(E{n}),E{n}<=Settings!$B$2),IF(E{n}>D{n}+Settings!$B$3/1440+1E-9,"Late arrival","On-time arrival"),IF(Settings!$B$2>D{n}+Settings!$B$3/1440+1E-9,"Overdue open","Open not due"))))'
        data.write_formula(i,7,formula,None,classified[row[0]])
    data.add_table(0,0,len(rows),7,{"name":"InboundAppointments","columns":[{"header":n} for n in names],"style":"Table Style Medium 2"})
    data.conditional_format(1,7,len(rows),7,{"type":"text","criteria":"containing","value":"Overdue","format":alert})
    dash.set_column("A:G",19);dash.set_row(0,34);dash.merge_range("A1:G1","Inbound Appointment Tracker",title)
    dash.merge_range("A2:G2","Synthetic portfolio demo | IST | Fixed snapshot: 7 Dec 2026, 18:00")
    labels=["Vendor ID","Vendor","Total","Arrived","Late arrivals","Overdue open","On-time %"]
    dash.write_row("A4",labels,head)
    for i,(vid,name,total,arrived,late,overdue,ontime) in enumerate(summary,4):
        n=i+1
        vidcol="InboundAppointments[Vendor ID]"
        cls="InboundAppointments[Classification]"
        dash.write_row(i,0,[vid,name])
        dash.write_formula(i,2,f'=COUNTIF({vidcol},A{n})',None,total)
        dash.write_formula(i,3,f'=E{n}+COUNTIFS({vidcol},A{n},{cls},"On-time arrival")',None,arrived)
        dash.write_formula(i,4,f'=COUNTIFS({vidcol},A{n},{cls},"Late arrival")',None,late)
        dash.write_formula(i,5,f'=COUNTIFS({vidcol},A{n},{cls},"Overdue open")',None,overdue)
        dash.write_formula(i,6,f'=IF(D{n}=0,"",(D{n}-E{n})/D{n})',percent,ontime if ontime is not None else "")
    dash.merge_range("A12:G13","On-time rate is calculated among arrivals only. Open and cancelled appointments are excluded from the denominator.",wrap)
    chart=wb.add_chart({"type":"column"})
    for col in ("E","F"):
        chart.add_series({"name":f"=Dashboard!${col}$4","categories":"=Dashboard!$B$5:$B$10","values":f"=Dashboard!${col}$5:${col}$10"})
    chart.set_title({"name":"Late arrivals and overdue appointments by vendor"})
    chart.set_y_axis({"name":"Appointments","major_unit":1})
    dash.insert_chart("A15",chart,{"x_scale":1.3,"y_scale":1.2})
    wb.close()
    print(len(rows),"appointments",Counter(classified.values()))

if __name__=="__main__":
    build()
