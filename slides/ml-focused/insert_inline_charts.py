from pathlib import Path
import json
import math
import re
root=Path(__file__).resolve().parent
D=json.loads((root/'assets/plotting_data.json').read_text())
tex=root/'Machine_Learning_Presentation.tex'
s=tex.read_text()

def node(x,y,text,opts=''):
 return rf'\node[{opts}] at ({x:.3f},{y:.3f}) {{{text}}};'+'\n'

def hist(key,color):
 d=D[key];o=rf'\begin{{tikzpicture}}[x=1.68cm,y=6.4cm]'+ '\n'
 o+=node(1.5,.48,d['title'],r'font=\bfseries,text=Ink')
 for b in d['histogram']:
  x=b['log10_price']-4;h=b['fraction']
  o+=rf'\fill[{color},rounded corners=.4pt] ({x-.065:.4f},0) rectangle ({x+.065:.4f},{h:.5f});'+'\n'
 o+=r'\draw[Muted] (0,.4)--(0,0)--(3,0);'+'\n'
 for value in (0,.2,.4):
  o+=node(-.035,value,f'{value*100:.0f}'+r'\%',r'font=\fontsize{7}{8}\selectfont,anchor=east,text=Muted')
 for x,lab in [(0,'10,000'),(1,'100,000'),(2,'1,000,000'),(3,'10,000,000')]:
  o+=node(x,-.03,lab,r'font=\fontsize{7}{8}\selectfont,anchor=north')
 o+=node(1.5,-.095,'Price (USD; logarithmic axis)',r'font=\scriptsize,text=Muted')
 o+=r'\end{tikzpicture}'
 return o
histogram=r'\centering'+hist('ames','Indigo')+r'\hspace{.7cm}'+hist('king_county','Teal')+'\n'
def replace_chart(key, content):
 global s
 pattern = r'% BEGIN GENERATED:'+key+r'\n.*?% END GENERATED:'+key
 if len(re.findall(pattern,s,re.S)) != 1:
  raise ValueError(f'Missing or duplicate chart block: {key}')
 s=re.sub(pattern,lambda _: '% BEGIN GENERATED:'+key+'\n'+content+'\n% END GENERATED:'+key,s,flags=re.S)
replace_chart('HISTOGRAM',histogram)

short={'XGBoost':'XGBoost d4','XGBoost (depth 3)':'XGBoost d3','Median baseline':'Median','Random Forest':'Random forest','Ridge':'Ridge'}
def cv(key):
 d=D[key]; rows=d['cv'];maximum=max(r['cv_rmse']+r['cv_rmse_std'] for r in rows)/1000;o=r'\begin{tikzpicture}[x=1cm,y=1cm]'+'\n'
 o+=node(3.1,3.8,d['title'],r'font=\bfseries,text=Ink')
 for i,row in enumerate(rows):
  y=3.1-i*.58;value=row['cv_rmse']/1000;width=value/maximum*2.75;std=row['cv_rmse_std']/1000/maximum*2.75
  col='Indigo' if row['model']=='XGBoost' else 'Teal!45'
  o+=node(0,y,short[row['model']],r'anchor=west,font=\scriptsize')
  o+=rf'\fill[{col},rounded corners=1pt] (1.85,{y-.14:.3f}) rectangle ({1.85+width:.3f},{y+.14:.3f});'+'\n'
  o+=rf'\draw[Muted] ({1.85+width-std:.3f},{y:.3f})--({1.85+width+std:.3f},{y:.3f});'+'\n'
  o+=node(5.0,y,f'{value:,.1f}',r'anchor=west,font=\scriptsize')
 o+=node(3.1,-.05,r'RMSE (USD thousands); lower is better',r'font=\scriptsize,text=Muted')
 o+=r'\path (0,-.25) rectangle (6.15,4);\end{tikzpicture}'
 return o
replace_chart('CVPLOT',r'\centering'+cv('ames')+r'\hspace{.1cm}'+cv('king_county')+'\n')

def errors(key):
 d=D[key];rows=d['baseline_segments'];maximum=math.ceil(max(r['mae'] for r in rows)/1000/50)*50;o=r'\begin{tikzpicture}[x=1cm,y=1cm]'+'\n'
 o+=node(2.6,3.65,d['title'],r'font=\bfseries')
 o+=node(2.6,3.25,'Mean absolute error (USD thousands)',r'font=\scriptsize,text=Muted')
 for i,r in enumerate(rows):
  x=.85+i*1.13;h=r['mae']/1000/maximum*2.45;col='Orange' if i==3 else 'Teal'
  o+=rf'\fill[{col},rounded corners=1pt] ({x:.3f},.35) rectangle ({x+.60:.3f},{h+.35:.3f});'+'\n'
  o+=node(x+.30,h+.53,f"{r['mae']/1000:.1f}",r'font=\scriptsize')
  o+=node(x+.30,.08,'Q'+str(i+1),r'font=\scriptsize,text=Muted')
 o+=r'\draw[Line] (.6,2.8)--(.6,.35)--(5.1,.35);'
 for value in (0,maximum/2,maximum):
  o+=node(.5,.35+value/maximum*2.45,f'{value:g}',r'anchor=east,font=\fontsize{7}{8}\selectfont,text=Muted')
 o+=node(2.8,-.3,'Actual price quartile (Q4 = most expensive)',r'font=\scriptsize,text=Muted')
 o+=r'\path (0,-.55) rectangle (6,3.9);\end{tikzpicture}'
 return o
replace_chart('ERRORPLOT',r'\centering'+errors('ames')+r'\hspace{.15cm}'+errors('king_county')+'\n')

def coverage(key):
 d=D[key];o=r'\begin{tikzpicture}[x=1cm,y=.84cm]'+'\n';o+=node(2.5,3.2,d['title'],r'font=\bfseries')
 for i,(a,b) in enumerate(zip(d['baseline_segments'],d['cqr_segments'])):
  x=.65+i*1.18
  for offset,r,col in [(0,a,'Indigo'),(.35,b,'Teal')]:
   h=r['coverage']*2.15
   o+=rf'\fill[{col}] ({x+offset:.3f},.35) rectangle ({x+offset+.28:.3f},{h+.35:.3f});'+'\n'
   o+=node(x+offset+.14,h+.48,str(round(r['coverage']*100)),r'font=\fontsize{6.5}{7}\selectfont')
  o+=node(x+.32,.08,'Q'+str(i+1),r'font=\scriptsize,text=Muted')
 o+=r'\draw[Orange,dashed] (.4,2.285)--(5.2,2.285);'
 o+=node(5.2,2.65,'90\%',r'font=\scriptsize,text=Orange')
 o+=r'\path (0,-.1) rectangle (6,3.5);\end{tikzpicture}'
 return o
chart=r'\centering'+coverage('ames')+r'\hspace{.1cm}'+coverage('king_county')+r'\par'+'\n'
chart+=r'{\small\textcolor{Indigo}{\rule{9pt}{7pt}} Fixed conformal\quad\textcolor{Teal}{\rule{9pt}{7pt}} CQR\quad \textcolor{Orange}{---} 90\% target}\par\vspace{.12cm}'+'\n'
chart+=r'\small\begin{tabular}{lcc}\toprule & \textbf{Ames} & \textbf{King County}\\\midrule Mean width (fixed $\rightarrow$ CQR)&\$117,866 $\rightarrow$ \$100,178&\$418,804 $\rightarrow$ \$483,483\\\bottomrule\end{tabular}'+'\n'
chart+=r'\source{King: Q4 coverage rises 65.4\% $\rightarrow$ 82.4\%, but Q1 falls 98.3\% $\rightarrow$ 82.2\%. Bars show coverage (\%); Q1--Q4 are actual-price quartiles.}'+'\n'
replace_chart('CQRCHART',chart)
tex.write_text(s)
print('Standalone TeX size:',tex.stat().st_size)
