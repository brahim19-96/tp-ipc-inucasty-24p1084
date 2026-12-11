"""Graphiques vectoriels calculés exclusivement depuis le CSV de mesures."""
from pathlib import Path
import csv
import math
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

root=Path(__file__).resolve().parents[1]
rows=[r for r in csv.DictReader((root/'resultats/mesures.csv').open()) if r['test']=='normal']
assert len(rows)==24 and all(r['erreurs']=='0' for r in rows)
out=root/'document/graphiques';out.mkdir(exist_ok=True)
palette=['#007F86','#E09B35','#6252A3']
for field,title,unit in [('messages_par_seconde','Debit','messages/s'),('mediane_us','Latence mediane','microsecondes'),('p99_us','Latence p99','microsecondes')]:
    c=Canvas(str(out/f'{field}.pdf'),pagesize=(600,245))
    c.setFont('Helvetica-Bold',12);c.drawString(40,228,f'{title} - {unit}')
    vmax=max(float(r[field]) for r in rows)*1.08
    for panel,size in enumerate([64,4096]):
        x0=50+panel*295;y0=51;w=240;h=151
        c.setFont('Helvetica',9);c.drawString(x0,211,f'Charge utile : {size} octets')
        for tick in range(5):
            v=vmax*tick/4;y=y0+h*tick/4
            c.setStrokeColor(HexColor('#DBE1E5'));c.line(x0,y,x0+w,y)
            c.setFillColor(HexColor('#333333'));c.setFont('Helvetica',7)
            c.drawRightString(x0-4,y-2,f'{v:,.0f}')
        for group,transport in enumerate(['fifo','unix','mq','shm']):
            for j,clients in enumerate([1,4,16]):
                row=next(r for r in rows if r['transport']==transport and int(r['clients'])==clients and int(r['taille_octets'])==size)
                x=x0+group*60+j*15+4
                c.setFillColor(HexColor(palette[j]));c.rect(x,y0,12,h*float(row[field])/vmax,stroke=0,fill=1)
            c.setFillColor(HexColor('#333333'));c.setFont('Helvetica',8);c.drawCentredString(x0+group*60+26,38,transport)
    for j,count in enumerate([1,4,16]):
        x=140+j*115;c.setFillColor(HexColor(palette[j]));c.rect(x,13,10,8,stroke=0,fill=1)
        c.setFillColor(HexColor('#333333'));c.setFont('Helvetica',8);c.drawString(x+15,13,f'{count} client(s)')
    c.save()
