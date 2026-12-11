from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, Color
from pathlib import Path

OUT = Path(__file__).resolve().parent
pdfmetrics.registerFont(TTFont('Arial', '/System/Library/Fonts/Supplemental/Arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
NAVY=HexColor('#112B3C'); TEAL=HexColor('#087E80'); GOLD=HexColor('#D89739'); TEXT=HexColor('#173449'); MUTED=HexColor('#526B79'); WHITE=HexColor('#FFFFFF'); LIGHT=HexColor('#EFF6F5'); PAPER=HexColor('#F6F8FA'); LINE=HexColor('#CAD8DD')

def label(c,x,y,s,size=11,color=TEXT,bold=False):
    c.setFillColor(color); c.setFont('ArialBold' if bold else 'Arial',size); c.drawString(x,y,s)

def box(c,x,y,w,h,title,lines,accent=TEAL):
    c.setFillColor(WHITE); c.setStrokeColor(LINE); c.setLineWidth(.8); c.roundRect(x,y,w,h,9,stroke=1,fill=1)
    c.setFillColor(accent); c.roundRect(x+11,y+h-19,25,3,1.5,stroke=0,fill=1)
    label(c,x+11,y+h-35,title,11,TEXT,True)
    for i,t in enumerate(lines): label(c,x+11,y+h-51-i*14,t,9.5,MUTED)

def arrow(c,x1,y1,x2,y2,color=TEAL,dashed=False):
    from math import atan2,cos,sin,pi
    c.setStrokeColor(color);c.setFillColor(color);c.setLineWidth(1.5);c.setDash([4,3] if dashed else [])
    c.line(x1,y1,x2,y2);c.setDash([])
    a=atan2(y2-y1,x2-x1); size=6
    p=c.beginPath();p.moveTo(x2,y2);p.lineTo(x2-size*cos(a-.48),y2-size*sin(a-.48));p.lineTo(x2-size*cos(a+.48),y2-size*sin(a+.48));p.close();c.drawPath(p,stroke=0,fill=1)

def header(c,title,subtitle):
    c.setFillColor(PAPER); c.rect(0,0,900,450,stroke=0,fill=1)
    label(c,25,416,title,20,NAVY,True);label(c,25,395,subtitle,10,MUTED)
    c.setStrokeColor(LINE);c.line(25,382,875,382)

def footer(c,text):
    label(c,27,18,text,9,MUTED)

c=canvas.Canvas(str(OUT/'system_architecture.pdf'),pagesize=(900,450));header(c,'System architecture','Separate public serving and local data-engineering workflows')
label(c,26,354,'PUBLIC DEMO  /  ONLINE INFERENCE',10,TEAL,True)
box(c,27,241,150,94,'User browser',['Select market and home','features; view results'])
box(c,220,241,180,94,'React + Vite frontend',['Sites hosting','Form, charts and SHAP view'])
box(c,443,241,180,94,'FastAPI backend',['Vercel serverless API','Input validation + inference'])
box(c,666,241,207,94,'Model artifacts',['XGBoost point model','CQR models + calibration'])
for a,b in [(177,220),(400,443),(623,666)]:arrow(c,a,288,b,288)
label(c,26,212,'OFFLINE  /  WEEKLY ORCHESTRATION',10,TEAL,True)
box(c,27,100,162,90,'Local snapshots',['Ames + King County','Checksum verification'])
box(c,231,100,187,90,'Airflow + data lake',['Bronze CSV; silver Parquet','Quality checks + training'])
box(c,460,100,177,90,'Gold artifacts',['New models and reports','Manual promotion to API'],GOLD)
box(c,679,100,194,90,'DuckDB warehouse',['Annual summaries','Run metrics and metadata'])
for a,b in [(189,231),(418,460),(637,679)]:arrow(c,a,145,b,145)
arrow(c,550,192,550,235,GOLD,True)
label(c,560,213,'manual promotion',9,GOLD,True)
footer(c,'Airflow runs locally when Docker is active. The pipeline does not fetch new listings or publish models automatically.')
c.save()

c=canvas.Canvas(str(OUT/'ml_workflow.pdf'),pagesize=(900,450));header(c,'Model development and evaluation','The process runs independently for Ames and King County')
label(c,26,356,'1  /  SPLIT BEFORE FITTING',10,TEAL,True)
box(c,26,258,170,80,'Market dataset',['Input features + sale price','King County grouped by ID'])
box(c,240,258,170,80,'Fit subset',['Group split: ~64%','5-fold GroupKFold for CV'])
box(c,454,258,170,80,'Calibration set',['Group split: ~16%','Conformal correction'])
box(c,668,258,205,80,'Test set',['Group split: ~20%','MAE, RMSE, R²; diagnostics'])
c.setStrokeColor(TEAL); c.setLineWidth(1.3); c.line(111,258,111,246); c.line(111,246,770,246)
for x in (325,539,770): arrow(c,x,246,x,257)
label(c,26,228,'2  /  FIT AND SELECT USING TRAINING DATA ONLY',10,TEAL,True)
box(c,26,115,247,90,'Preprocess inside each fold',['House age; median imputation','Scaling + one-hot encoding','Target: log1p(price)'])
box(c,315,115,245,90,'Compare candidate models',['Median, Ridge, Random Forest','Two XGBoost configurations','Select lowest mean CV RMSE'])
box(c,602,115,271,90,'Fit selected model',['Train once on fit subset','Point-price prediction','CQR fits 5% / 95% quantiles'],GOLD)
arrow(c,273,160,315,160);arrow(c,560,160,602,160)
footer(c,'Splits are approximate group proportions. Ames lacks a property ID. The reused test set supports exploratory analysis only.')
c.save()
print('Generated system_architecture.pdf and ml_workflow.pdf')
