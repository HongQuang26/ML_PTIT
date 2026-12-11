"""Generate slide plotting data from checked-in experiment artifacts; no training."""
import csv,json,math,random,subprocess
from pathlib import Path
from statistics import mean
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
ROOT=Path(__file__).resolve().parents[3]/'residential-property-market-analysis'
OUT=Path(__file__).resolve().parent
NAVY='#15273F';INDIGO='#5B5FD6';TEAL='#008F8B';ORANGE='#E99A40';GREY='#61718A';GRID='#E5EBF1'
W,H=1200,560

def rows(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def q(a,p):
 a=sorted(a);x=(len(a)-1)*p;l=math.floor(x);h=math.ceil(x);return a[l]+(a[h]-a[l])*(x-l)
def text(c,x,y,s,size=18,color=NAVY,bold=False):
 c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,s)
def line(c,x1,y1,x2,y2,color=GRID,dash=None):
 c.setStrokeColor(HexColor(color));c.setLineWidth(1);c.setDash(dash or []);c.line(x1,y1,x2,y2);c.setDash([])
def document(name):
 c=canvas.Canvas(str(OUT/(name+'.pdf')),pagesize=(W,H));c.setFillColor(HexColor('#FFFFFF'));c.rect(0,0,W,H,fill=1,stroke=0);return c
def finish(c,name):
 c.save();subprocess.run(['pdftoppm','-png','-scale-to','2400','-singlefile',str(OUT/(name+'.pdf')),str(OUT/name)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

result={}
for market,title in [('ames','Ames'),('king_county','King County')]:
 d=rows(ROOT/'data'/f'{market}.csv');target='Sale_Price' if market=='ames' else 'price';prices=[float(r[target]) for r in d]
 test=rows(ROOT/'artifacts'/f'{market}_test_predictions.csv');actual=[float(r['actual']) for r in test]
 cuts=[q(actual,p) for p in (.25,.5,.75)];groups=[[] for _ in range(4)]
 for r in test:
  i=sum(float(r['actual'])>cut for cut in cuts);groups[i].append(r)
 metrics=json.loads((ROOT/'artifacts'/f'{market}_metrics.json').read_text());radius=metrics['interval_radius'];cqr=json.loads((ROOT/'artifacts'/f'{market}_cqr.json').read_text())
 baseline=[{'count':len(g),'coverage':mean(r['covered']=='True' for r in g),'mae':mean(abs(float(r['error'])) for r in g),'bias':mean(float(r['error']) for r in g),'mean_width':mean(float(r['predicted'])+radius-max(0,float(r['predicted'])-radius) for r in g)} for g in groups]
 logprices=[math.log10(p) for p in prices];lower,upper=4.0,7.0;nb=20;bins=[0]*nb
 for v in logprices:bins[min(nb-1,max(0,int((v-lower)/(upper-lower)*nb)))]+=1
 histogram=[{'log10_price':round(lower+(i+.5)*(upper-lower)/nb,3),'fraction':round(v/len(prices),5)} for i,v in enumerate(bins)]
 random.seed(42);sample=random.sample(test,min(140,len(test)));cap=q(actual,.99)
 scatter=[{'actual_k':round(float(r['actual'])/1000,2),'predicted_k':round(float(r['predicted'])/1000,2),'error_k':round(float(r['error'])/1000,2)} for r in sample if float(r['actual'])<=cap and float(r['predicted'])<=cap]
 result[market]={'title':title,'n':len(prices),'histogram':histogram,'cv':[{k:(r[k] if k=='model' else round(float(r[k]),3)) for k in ('model','cv_rmse','cv_rmse_std','cv_mae','cv_r2')} for r in rows(ROOT/'artifacts'/f'{market}_cv.csv')],'scatter':scatter,'scatter_cap_k':round(cap/1000,2),'baseline_segments':baseline,'cqr_segments':cqr['segments'],'coverage':metrics['coverage'],'cqr_coverage':cqr['coverage'],'mean_width':mean(float(r['predicted'])+radius-max(0,float(r['predicted'])-radius) for r in test),'cqr_mean_width':cqr['mean_width']}
(OUT/'plotting_data.json').write_text(json.dumps(result,separators=(',',':')))

c=document('price_log_distribution')
for j,(market,color) in enumerate([('ames',TEAL),('king_county',INDIGO)]):
 r=result[market];x0=70+j*590;y0=90;pw=490;ph=350;text(c,x0,490,r['title'],25,bold=True);text(c,x0,460,f"n = {r['n']:,}",17,GREY)
 for t in (0,.10,.20,.30,.40):
  y=y0+ph*t/.40;line(c,x0,y,x0+pw,y);text(c,x0-43,y-5,f'{t:.0%}',14,GREY)
 for b in r['histogram']:
  x=x0+pw*(b['log10_price']-4.0)/3.0;h=ph*b['fraction']/.40;c.setFillColor(HexColor(color));c.rect(x-10,y0,20,h,fill=1,stroke=0)
 for val in (4,4.5,5,5.5,6,6.5,7):text(c,x0+pw*(val-4.0)/3.0-12,y0-25,str(val),15,GREY)
 text(c,x0+130,30,'log10 sale price (USD)',18,GREY)
finish(c,'price_log_distribution')

c=document('cv_rmse_comparison')
for j,market in enumerate(result):
 r=result[market];x0=220+j*590;y0=90;pw=320;ph=325;cap=max(t['cv_rmse'] for t in r['cv'])/1000*1.08;text(c,x0-150,490,r['title'],25,bold=True)
 for i,t in enumerate(r['cv']):
  y=410-i*65;bar=pw*t['cv_rmse']/1000/cap;c.setFillColor(HexColor(TEAL if t['model']=='XGBoost' else '#CBD3E9'));c.roundRect(x0,y,bar,28,4,fill=1,stroke=0);text(c,x0-155,y+7,t['model'].replace('Median baseline','Median'),15,GREY);text(c,x0+bar+8,y+7,f"{t['cv_rmse']/1000:.1f}",16,NAVY,True)
 text(c,x0-50,45,'Mean validation RMSE (USD thousands)',17,GREY)
finish(c,'cv_rmse_comparison')

c=document('prediction_diagnostics')
for j,market in enumerate(result):
 r=result[market];x0=90+j*590;y0=80;pw=420;ph=350;cap=r['scatter_cap_k'];text(c,x0,490,r['title'],25,bold=True)
 for f in (0,.25,.5,.75,1):
  line(c,x0+pw*f,y0,x0+pw*f,y0+ph);line(c,x0,y0+ph*f,x0+pw,y0+ph*f);text(c,x0+pw*f-10,y0-24,str(round(cap*f)),14,GREY);text(c,x0-47,y0+ph*f-5,str(round(cap*f)),14,GREY)
 line(c,x0,y0,x0+pw,y0+ph,ORANGE,[5,4]);c.setFillColor(Color(0,.56,.55,alpha=.45))
 for p in r['scatter']:c.circle(x0+pw*p['actual_k']/cap,y0+ph*p['predicted_k']/cap,2.5,fill=1,stroke=0)
 text(c,x0+100,25,'Actual price (USD thousands)',17,GREY);text(c,x0,450,'Predicted price (USD thousands)',17,GREY)
finish(c,'prediction_diagnostics')

c=document('interval_tradeoff')
for j,market in enumerate(result):
 r=result[market];x0=80+j*590;y0=110;pw=470;ph=270;text(c,x0,495,r['title'],25,bold=True)
 for v in (0,.5,.9,1):
  y=y0+ph*v;line(c,x0,y,x0+pw,y,GREY if v==.9 else GRID,[4,4] if v==.9 else None);text(c,x0-40,y-5,f'{v:.0%}',14,GREY)
 for i,(b,a) in enumerate(zip(r['baseline_segments'],r['cqr_segments'])):
  x=x0+25+i*115
  for dx,val,color in [(0,b['coverage'],TEAL),(34,a['coverage'],ORANGE)]:
   c.setFillColor(HexColor(color));c.rect(x+dx,y0,27,ph*val,fill=1,stroke=0);text(c,x+dx-1,y0+ph*val+7,f'{val:.0%}',13,NAVY)
  text(c,x+8,y0-25,['Low','Mid-low','Mid-high','High'][i],14,GREY)
 text(c,x0,430,f"Mean width: ${r['mean_width']/1000:.0f}k -> ${r['cqr_mean_width']/1000:.0f}k",18,GREY)
 text(c,x0,48,'Fixed conformal',17,TEAL,True);text(c,x0+190,48,'CQR',17,ORANGE,True)
finish(c,'interval_tradeoff')
print('Generated plotting_data.json and four PNG/PDF previews')
