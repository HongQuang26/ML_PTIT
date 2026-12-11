#!/usr/bin/env python3
"""Regenerate vector figures from the project's tracked data and experiment artifacts."""
import csv, json, math, random
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color

BASE = next((parent / 'residential-property-market-analysis' for parent in Path(__file__).resolve().parents if (parent / 'residential-property-market-analysis').is_dir()), Path('residential-property-market-analysis'))
OUT = Path(__file__).resolve().parent
ART = BASE / 'artifacts'
NAVY=HexColor('#153449'); TEAL=HexColor('#177d75'); GOLD=HexColor('#db9b3c'); GRID=HexColor('#e0e8eb'); GREY=HexColor('#58707a'); LIGHT=HexColor('#dcebe9')
W,H=780,340

def source(path):
    with path.open(newline='', encoding='utf8') as f: return list(csv.DictReader(f))
def title(c, a, b):
    c.setFillColor(NAVY); c.setFont('Helvetica-Bold', 20); c.drawString(25, H-29, a)
    c.setFillColor(GREY); c.setFont('Helvetica', 10); c.drawString(25, H-46, b)
def text(c,x,y,t,size=9,color=GREY,font='Helvetica'):
    c.setFont(font,size); c.setFillColor(color); c.drawString(x,y,t)
def end(c): c.showPage(); c.save()

def cv():
    c=canvas.Canvas(str(OUT/'model_cv_rmse.pdf'),pagesize=(W,H)); title(c,'Model selection: cross-validated error','GroupKFold (5 folds) on the training partition; smaller RMSE is better. Values shown in historical USD thousands.')
    for j,(name,key) in enumerate([('Ames, Iowa','ames'),('King County, Washington','king_county')]):
        rows=source(ART/f'{key}_cv.csv'); x=30+j*385; top=H-80
        text(c,x,top,name,13,NAVY,'Helvetica-Bold'); maxval=max(float(r['cv_rmse']) for r in rows)/1000; scale=180/maxval
        for i,r in enumerate(rows):
            y=top-30-i*36; label=r['model'].replace(' (depth 3)',' (d=3)'); val=float(r['cv_rmse'])/1000
            text(c,x,y+2,label,10,NAVY); c.setFillColor(TEAL if r['model']=='XGBoost' else LIGHT); c.roundRect(x+125,y,scale*val,13,3,fill=1,stroke=0)
            text(c,x+130+scale*val,y+2,f'{val:,.1f}',9,NAVY,'Helvetica-Bold' if r['model']=='XGBoost' else 'Helvetica')
    text(c,25,12,'Selection metric: mean fold RMSE. Models are fitted independently for each market.',9,GREY); end(c)

def distribution():
    c=canvas.Canvas(str(OUT/'price_distribution.pdf'),pagesize=(W,H)); title(c,'Historical sale-price distributions','Full dataset; prices above the 99th percentile are omitted from the histogram to make the main distribution legible.')
    for j,(name,key,price) in enumerate([('Ames, Iowa','ames','Sale_Price'),('King County, Washington','king_county','price')]):
        vals=sorted(float(row[price]) for row in source(BASE/'data'/f'{key}.csv')); n=len(vals); cap=vals[int(.99*(n-1))]; bins=24; counts=[0]*bins
        for v in vals:
            if v<=cap: counts[min(int(v/cap*bins),bins-1)]+=1
        maxc=max(counts); x0=48+j*385; y0=70; width=310; height=185
        text(c,x0,265,f'{name}  |  n = {n:,}',12,NAVY,'Helvetica-Bold');
        for i,number in enumerate(counts):
            c.setFillColor(TEAL); c.rect(x0+i*width/bins,y0,width/bins-1,height*number/maxc,fill=1,stroke=0)
        c.setStrokeColor(GRID); c.line(x0,y0,x0+width,y0)
        for v in range(5):
            tick=cap*v/4; x=x0+width*v/4; c.line(x,y0,x,y0-4); text(c,x-6,y0-17,f'{tick/1000:,.0f}',8,GREY)
        text(c,x0,y0-35,'Sale price (USD thousands)',9,GREY)
        med=vals[n//2]; text(c,x0+165,265,f'Median ${med/1000:,.0f}k',10,TEAL,'Helvetica-Bold')
    text(c,25,12,'Price levels refer to the original transaction years; no inflation adjustment.',9,GREY); end(c)

def coverage():
    c=canvas.Canvas(str(OUT/'coverage_comparison.pdf'),pagesize=(W,H)); title(c,'Prediction-interval coverage by true-price quartile','Exploratory comparison on the previously inspected test set; nominal marginal coverage = 90%.')
    for j,(name,key) in enumerate([('Ames, Iowa','ames'),('King County, Washington','king_county')]):
        rows=source(ART/f'{key}_test_predictions.csv'); rows.sort(key=lambda r:float(r['actual'])); groups=json.loads((ART/f'{key}_cqr.json').read_text())['segments']; n=len(rows)
        x0=45+j*385; y0=68; height=180; width=300; text(c,x0,270,name,12,NAVY,'Helvetica-Bold')
        c.setStrokeColor(GREY); c.setDash(3,3); y=y0+height*.9;c.line(x0,y,x0+width,y);c.setDash();text(c,x0+width-22,y+3,'90%',8,GREY)
        cursor=0
        for i,g in enumerate(groups):
            block=rows[cursor:cursor+g['count']];cursor+=g['count']; base=sum(r['covered']=='True' for r in block)/len(block); q=g['coverage']; x=x0+25+i*70
            for k,(val,color) in enumerate([(base,TEAL),(q,GOLD)]):
                c.setFillColor(color);c.rect(x+k*23,y0,19,height*val,fill=1,stroke=0)
                text(c,x+k*23-2,y0+height*val+4,f'{val*100:.0f}',8,NAVY)
            text(c,x+9,y0-16,f'Q{i+1}',9,GREY)
        text(c,x0,y0-35,'True-price quartile (Q4 = most expensive)',9,GREY)
    c.setFillColor(TEAL);c.rect(300,15,9,9,fill=1,stroke=0);text(c,314,15,'Split conformal',9,GREY)
    c.setFillColor(GOLD);c.rect(420,15,9,9,fill=1,stroke=0);text(c,434,15,'CQR',9,GREY)
    end(c)

def residual_scatter():
    c=canvas.Canvas(str(OUT/'predicted_vs_actual.pdf'),pagesize=(W,H)); title(c,'Predicted vs. actual sale prices','Held-out test observations. Axes are clipped at the 99th percentile of actual prices; extreme points are omitted.')
    for j,(name,key) in enumerate([('Ames, Iowa','ames'),('King County, Washington','king_county')]):
        rows=source(ART/f'{key}_test_predictions.csv'); actual=sorted(float(r['actual']) for r in rows); cap=actual[int(.99*(len(actual)-1))]; x0=63+j*385;y0=70;size=190
        text(c,x0,270,f'{name}  |  n = {len(rows):,}',12,NAVY,'Helvetica-Bold'); c.setStrokeColor(GRID);c.line(x0,y0,x0+size,y0);c.line(x0,y0,x0,y0+size)
        c.setStrokeColor(GOLD);c.setLineWidth(1.3);c.line(x0,y0,x0+size,y0+size);c.setLineWidth(1)
        c.setFillColor(Color(.09,.43,.4,alpha=.32))
        for r in rows:
            a,p=float(r['actual']),float(r['predicted'])
            if 0<=a<=cap and 0<=p<=cap:c.circle(x0+size*a/cap,y0+size*p/cap,1.35,fill=1,stroke=0)
        for k in (0,1,2):
            n=cap*k/2/1000; pos=size*k/2; text(c,x0+pos-6,y0-13,f'{n:.0f}',8,GREY);text(c,x0-32,y0+pos-3,f'{n:.0f}',8,GREY)
        text(c,x0+10,y0-32,'Actual price (USD thousands)',9,GREY);text(c,x0,y0+size+5,'Predicted price (USD thousands)',9,GREY)
    text(c,25,12,'Gold diagonal = perfect prediction. Results are not current-market estimates.',9,GREY);end(c)

if __name__=='__main__':
    cv(); distribution(); coverage(); residual_scatter()
