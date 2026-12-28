import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch as Box
from matplotlib.backends.backend_pdf import PdfPages
N,R,C,G,O,W='#92929C','#E10600','#5E5E68','#3A3A45','#111116','#1C1C24'
plt.rcParams.update({'font.size':7,'axes.edgecolor':G,'pdf.fonttype':42})
Au='#D6AD52'; TX='#F5F5F5'; L='#C7C7CE'; PAL=[R,L,N,TX,C,'#44444E']
plt.rcParams.update({'text.color':TX,'axes.labelcolor':N,'xtick.color':N,'ytick.color':'#A3A3AD','axes.facecolor':W,'legend.labelcolor':TX})
def load(n):
    d=pd.read_csv(f'data/raw/f1db-{n}.csv',low_memory=False)
    return d[d.year<=2025].drop_duplicates() if 'year' in d else d
ra,rr,q,ps,fl,ds,cs=[load(n) for n in ['races','races-race-results','races-qualifying-results','races-pit-stops','races-fastest-laps','seasons-driver-standings','seasons-constructor-standings']]
rall=rr[rr.raceId.isin(ra.id)]; rr=rr[~rr.positionText.isin(['DNQ','DNPQ','DNP','DNS','EX'])]
dr,co,ci,cn=[load(n).set_index('id') for n in ['drivers','constructors','circuits','countries']]
fl=fl[fl.positionNumber==1]
rr=rr[rr.raceId.isin(ra.id)]; ra=ra[ra.id.isin(rr.raceId)]
D=lambda i:dr.name.get(i,i); T=lambda i:co.name.get(i,i); K=lambda i:ci.name.get(i,i)
win=rr[rr.positionNumber==1]; pod=rr[rr.positionNumber<=3]
dw=win.drop_duplicates(['raceId','driverId']).driverId.value_counts()
cw=win.drop_duplicates(['raceId','constructorId']).constructorId.value_counts()
dp=pod.drop_duplicates(['raceId','driverId']).driverId.value_counts()
cp=pod.drop_duplicates(['raceId','constructorId','positionNumber']).constructorId.value_counts()
dpt=ds.groupby('driverId').points.sum().sort_values(ascending=False)
cpt=cs.groupby('constructorId').points.sum().sort_values(ascending=False)
dt=ds[ds.championshipWon==True].driverId.value_counts()
ct=cs[cs.championshipWon==True].constructorId.value_counts()
starts=rr.drop_duplicates(['raceId','driverId']).driverId.value_counts()
reg=starts[starts>=100].index
fin=rr.dropna(subset=['positionNumber']); avgf=fin.groupby('driverId').positionNumber.mean()
std=fin.groupby('driverId').positionNumber.std()
avgq=q.groupby('driverId').positionNumber.mean()
g=fin[fin.gridPositionNumber.notna()].copy(); g['gain']=g.gridPositionNumber-g.positionNumber
gain=g.groupby('driverId').gain.sum()
# validation against F1DB's own career totals
for col,s in [('totalRaceWins',dw),('totalPodiums',dp),('totalChampionshipWins',dt)]:
    x=s.reindex(dr.index).fillna(0); base=dr[col]
    if ra.year.max()<pd.read_csv('data/raw/f1db-races-race-results.csv',usecols=['year']).year.max():
        print(col,'note: F1DB totals include seasons after 2025')
    print(col,'mismatching drivers:',int((x!=base).sum()))
def card(f,x,y,w,h,title=None,fc=W):
    f.patches.append(Box((x+.003,y+.005),w-.006,h-.01,boxstyle='round,pad=0.002,rounding_size=0.01',fc=fc,ec=G,transform=f.transFigure,zorder=-1))
    if title: f.text(x+w/2,y+h-.022,title,ha='center',va='center',fontsize=9,weight='bold',color=TX)
SL=[['Season','Country','Constructor'],['Season','Driver','Constructor'],['Season','Constructor'],['Season','Circuit']]
def page(title,tab):
    f=plt.figure(figsize=(16,9),facecolor=O); card(f,.005,.915,.305,.08)
    f.text(.015,.955,title,fontsize=12.5,weight='bold',va='center')
    f.text(.015,.928,'by Chukka Anusha  |  F1DB data, 1950–2025',fontsize=7,va='center',color=N)
    for i,l in enumerate(SL[tab]):
        x=.315+i*.093; card(f,x,.915,.092,.08); f.text(x+.012,.97,l,fontsize=8,color=N,va='center')
        f.text(x+.012,.937,'All  ▾',fontsize=9,weight='bold',va='center')
    for i,t in enumerate(['Overview','Driver','Constructor','Circuit & Trends']):
        x=[.65,.73,.815,.93][i]; f.text(x,.955,t,ha='center',fontsize=10,weight='bold',color=TX if i==tab else N)
        if i==tab: f.add_artist(plt.Line2D([x-.032,x+.032],[.937,.937],color=R,lw=3))
    return f
def kpis(f,items,x,y,w,h,cols):
    for i,(a,b) in enumerate(items):
        cx=x+(i%cols)*w/cols; cy=y-(i//cols)*h
        card(f,cx,cy,w/cols,h,fc='#303039'); f.patches.append(Box((cx+.009,cy+.018),.003,h-.036,boxstyle='square,pad=0',fc=(R if ('Win' in a or 'Most' in a or 'Titl' in a) else N),ec='none',transform=f.transFigure))
        f.text(cx+w/cols/2,cy+h*.68,a,ha='center',fontsize=9,color=N)
        f.text(cx+w/cols/2,cy+h*.28,b,ha='center',fontsize=16 if len(b)<12 else 11,weight='bold')
def ax(f,x,y,w,h,title,left=.075,bottom=.035):
    card(f,x,y,w,h,title); a=f.add_axes([x+left,y+bottom,w-left-.018,h-bottom-.055])
    a.spines[['top','right']].set_visible(False); a.tick_params(labelsize=8,length=0); return a
def hbar(f,box,title,s,name,c=N,left=.08):
    a=ax(f,*box,title,left=left); b=a.barh([name(i) for i in s.index],s.values,color=[R]+[c]*(len(s)-1))
    a.bar_label(b,labels=[f'{v:,.0f}' for v in s.values],padding=2,fontsize=8); a.invert_yaxis(); a.set_xticks([]); a.spines['bottom'].set_visible(False); a.margins(x=.12)
def vbar(f,box,title,s,name,c=N,ylab=''):
    a=ax(f,*box,title,left=.035,bottom=.07); b=a.bar(range(len(s)),s.values,color=[R]+[c]*(len(s)-1))
    a.bar_label(b,labels=[f'{v:,.0f}' for v in s.values],fontsize=7,padding=1,rotation=90 if s.max()>999 else 0); a.set_xticks(range(len(s)),[name(i).split()[-1] if name is D else name(i) for i in s.index],rotation=45,ha='right'); a.set_ylabel(ylab); a.margins(y=.2)
def donut(f,box,title,labels,vals,center):
    card(f,*box,title); x,y,w,h=box; a=f.add_axes([x+.004,y+.01,w*.56,h-.055])
    a.pie(vals,colors=([Au]+PAL[1:] if 'Titles' in title else PAL),startangle=90,counterclock=False,wedgeprops=dict(width=.36,ec=W))
    a.text(0,0,center,ha='center',va='center',fontsize=10,weight='bold')
    f.legend([plt.Rectangle((0,0),1,1,fc=c) for c in ([Au]+PAL[1:] if 'Titles' in title else PAL)[:len(vals)]],[f'{l}: {v:,.0f} ({v/sum(vals):.1%})' for l,v in zip(labels,vals)],loc='center left',bbox_to_anchor=(x+w*.54,y+h*.44),frameon=False,fontsize=7.8 if w>.22 else 7,handlelength=1 if w<.22 else 2,borderaxespad=0)
def top5(s,name):
    return [name(i) for i in s.head(5).index]+['Others'],list(s.head(5))+[s.iloc[5:].sum()]
def table(f,box,title,cols,rows,widths):
    card(f,*box,title); x,y,w,h=box; a=f.add_axes([x+.008,y+.012,w-.016,h-.052]); a.axis('off')
    t=a.table(cellText=rows,colLabels=cols,colWidths=widths,bbox=[0,0,1,1],cellLoc='center'); t.auto_set_font_size(False); t.set_fontsize(7.8)
    for (r,c),cell in t.get_celld().items():
        cell.set_edgecolor(G); cell.set_facecolor(R if r==0 else (W if r%2 else '#262630'))
        if r==0: cell.set_text_props(color=TX,weight='bold')
def chips(f,x,y,w,label,vals):
    f.text(x+w/2,y+.036,label+' (view)',ha='center',weight='bold',fontsize=8)
    card(f,x,y,w,.033); f.text(x+w/2,y+.0165,vals,ha='center',va='center',fontsize=7.5)
def note(f,x,y,w,h,title,lines):
    card(f,x,y,w,h,title)
    for i,l in enumerate(lines): f.text(x+.012,y+h-.055-i*.027,l,fontsize=7.5)
def trend(a,table_,ids,name):
    t=table_[table_.year>=2010]
    for i,c in zip(ids,[R,TX,N,'#FF7A75',C]):
        s=t[t[ids.name]==i].groupby('year').points.sum(); a.plot(s.index,s.values,color=c,marker='o',ms=2.5,label=name(i))
    a.legend(fontsize=7.8,frameon=False,ncol=3); a.set_ylabel('Points')
ids=lambda s,k:s.head(10).index.rename(k)
dec=(ra.year//10*10)
p=[]
# 1 overview
f=page('F1 Championship Overview',0); p.append(f)
kpis(f,[('Grands Prix Held',f'{len(ra):,}'),('Drivers (started a GP)',f'{rr.driverId.nunique():,}'),('Constructors (started a GP)',f'{rr.constructorId.nunique()}'),('Race Wins (driver credits)',f'{dw.sum():,}'),('Podium Finishes',f'{dp.sum():,}'),('Driver Championship Points',f'{dpt.sum():,.0f}')],.005,.80,.66,.105,3)
hbar(f,(.005,.35,.33,.34),'Race Wins by Driver (Top 10)',dw.head(10),D)
vbar(f,(.34,.35,.325,.34),'Constructor Points (Top 10)',cpt.head(10),T,C,'Points')
cc=ra.circuitId.map(ci.countryId).value_counts().head(12)
donut(f,(.67,.61,.325,.295),'Race Distribution by Country',*top5(ra.circuitId.map(ci.countryId).value_counts(),lambda i:{'United States of America':'USA'}.get(cn.name.get(i,i),cn.name.get(i,i))),f'{len(ra):,}\nraces')
pt=rall.positionText.astype(str)
res=[int(pt.str.isdigit().sum()),int((pt=='DNF').sum()),int(pt.isin(['DNQ','DNPQ','DNP']).sum())]
donut(f,(.67,.35,.325,.255),'Race Result Distribution (entries)',['Classified','Did not finish','Did not qualify','Other (DSQ/NC/DNS/EX)'],res+[len(pt)-sum(res)],f'{len(pt):,}')
ry=ra.year.value_counts().sort_index()
a=ax(f,.005,.005,.33,.34,'Races per Season',left=.03,bottom=.04); a.bar(ry.index,ry,color=R,width=.7); a.set_ylabel('Grands Prix'); a.set_xticks(range(1950,2026,5)); a.tick_params(axis='x',rotation=45)
ch=ds[ds.positionNumber==1].sort_values('year')
a=ax(f,.335,.005,.225,.34,"Champion's Points by Season",left=.03); a.plot(ch.year,ch.points,color=R,marker='.'); a.set_ylabel('Points (scoring rules vary)')
table(f,(.56,.005,.285,.34),'Top 10 Drivers Leaderboard',['Driver','Points','Wins','Podiums','Titles'],[[D(i),f'{v:,.1f}',dw.get(i,0),dp.get(i,0),dt.get(i,0)] for i,v in dpt.head(10).items()],[.42,.18,.12,.16,.12])
s25=ds[ds.year==2025].sort_values('positionDisplayOrder').head(5)
note(f,.845,.005,.15,.34,'Highlights',['Most driver wins:',f'{D(dw.index[0])} ({dw.iloc[0]})','Most team wins:',f'{T(cw.index[0])} ({cw.iloc[0]})','','2025 standings:']+[f'{int(r.positionNumber)}. {D(r.driverId).split()[-1]}  {r.points:g}' for r in s25.itertuples()])
# 2 drivers
f=page('F1 Driver Performance Analysis',1); p.append(f)
kpis(f,[('Drivers (started a GP)',f'{rr.driverId.nunique()}'),('Race Wins (driver credits)',f'{dw.sum():,}'),('Podiums',f'{dp.sum():,}'),('Driver Championship Points',f'{dpt.sum():,.0f}'),('Avg Finish (classified)',f'{fin.positionNumber.mean():.2f}'),('Avg Qualifying',f'{q.positionNumber.mean():.2f}')],.005,.81,.33,.095,2)
hbar(f,(.34,.605,.22,.30),'Top 10 by Wins',dw.head(10),D)
vbar(f,(.565,.605,.215,.30),'Top 10 by Points',dpt.head(10),D,C)
donut(f,(.785,.605,.21,.30),'Share of Podiums',*top5(dp,lambda i:D(i).split()[-1]),f'{dp.sum():,}')
a=ax(f,.005,.31,.33,.285,'Qualifying vs Finish (100+ starts)',left=.03,bottom=.05); j=pd.concat([avgq,avgf],axis=1).reindex(reg).dropna(); a.scatter(j.iloc[:,0],j.iloc[:,1],s=12,c=N); a.set_xlabel('Average qualifying position'); a.set_ylabel('Average finish')
a=ax(f,.34,.31,.44,.285,'Driver Points by Season, 2010–2025 (top 5 of 2025)',left=.03); trend(a,ds,pd.Index(s25.driverId,name='driverId'),D)
hbar(f,(.785,.31,.21,.285),'Most Positions Gained',gain.sort_values(ascending=False).head(10),D,C)
table(f,(.005,.005,.33,.30),'Most Consistent (100+ starts, lowest finish std. dev.)',['Driver','Std dev','Avg finish'],[[D(i),f'{v:.2f}',f'{avgf[i]:.2f}'] for i,v in std.reindex(reg).dropna().nsmallest(8).items()],[.5,.25,.25])
table(f,(.34,.005,.22,.30),'Best Qualifiers (100+ starts)',['Driver','Avg'],[[D(i),f'{v:.2f}'] for i,v in avgq.reindex(reg).dropna().nsmallest(8).items()],[.7,.3])
hbar(f,(.565,.005,.43,.30),'Top Drivers by Fastest Laps',fl.driverId.value_counts().head(8),D,L)
# 3 constructors
f=page('F1 Constructor Performance Analysis',2); p.append(f)
kpis(f,[('Constructors (started a GP)',f'{rr.constructorId.nunique()}'),('Constructor Points (1958+)',f'{cpt.sum():,.0f}'),('Race-Winning Teams',f'{len(cw)}'),('Podium Places',f'{cp.sum():,}'),('Title-Winning Teams',f'{len(ct)}'),('Titles Awarded',f'{ct.sum()}')],.005,.81,.99,.095,6)
hbar(f,(.005,.50,.245,.305),'Top 10 by Points',cpt.head(10),T)
vbar(f,(.255,.50,.245,.305),'Race Wins by Constructor',cw.head(10),T,C,'Wins')
donut(f,(.505,.50,.245,.305),'Constructor Points Distribution',*top5(cpt,T),f'{cpt.sum():,.0f}')
donut(f,(.755,.50,.24,.305),'Constructors Titles',*top5(ct,T),f'{ct.sum()}\ntitles')
a=ax(f,.005,.25,.495,.245,'Constructor Points by Season, 2010–2025',left=.03); trend(a,cs,ids(cpt,'constructorId')[:5],T)
s=cs[cs.year==2025].sort_values('positionDisplayOrder')
table(f,(.505,.005,.215,.49),'2025 Constructor Standings',['Pos','Team','Pts'],[[r.positionText,T(r.constructorId),f'{r.points:g}'] for r in s.itertuples()],[.15,.6,.25])
r25=rr[rr.year==2025]; sp=r25.groupby(['constructorId','driverId']).points.sum()
a=ax(f,.725,.005,.27,.49,'2025 Driver Contribution (GP points)',left=.035,bottom=.075)
for n,t in enumerate(s.constructorId):
    base=0
    for k,(d,v) in enumerate(sp[t].sort_values(ascending=False).items()):
        a.bar(n,v,bottom=base,color=[R,N,L,C][k%4])
        if v>100: a.text(n,base+v/2,D(d).replace(' Jr.','').split()[-1],ha='center',va='center',fontsize=7.5,rotation=90,color='#111116' if k else TX)
        base+=v
a.set_xticks(range(len(s)),[T(t) for t in s.constructorId],rotation=45,ha='right'); a.set_ylabel('Points')
a.legend([plt.Rectangle((0,0),1,1,fc=c) for c in [R,N,L]],['Top scorer','Second','Third'],frameon=False,fontsize=7.8)
table(f,(.005,.005,.495,.24),'Historical Comparison',['Team','Titles','Wins','Podiums','Points','2025 pos'],[[T(t),ct.get(t,0),cw.get(t,0),cp.get(t,0),f'{v:,.0f}',dict(zip(s.constructorId,s.positionText)).get(t,'–')] for t,v in cpt.head(5).items()],[.25,.13,.13,.15,.18,.16])
# 4 circuits and trends
f=page('F1 Circuit, Trends & Growth Analysis',3); p.append(f)
hosted=ra.circuitId.value_counts()
kpis(f,[('Circuits',f'{ra.circuitId.nunique()}'),('Grands Prix Held',f'{len(ra):,}'),('Driver-Laps Recorded',f'{rr.laps.sum():,.0f}'),('Fastest-Lap Records',f'{len(fl):,}'),('Most Hosted',f'{K(hosted.index[0])} ({hosted.iloc[0]})'),('Wins From Pole',f'{win.gridPositionNumber.eq(1).sum()/win.gridPositionNumber.notna().sum():.1%}')],.005,.81,.99,.095,6)
hbar(f,(.005,.41,.245,.395),'Races Held (= Race Wins) by Circuit',hosted.head(12),K)
hbar(f,(.255,.41,.245,.395),'Fastest Laps by Driver',fl.driverId.value_counts().head(12),D,C)
a=ax(f,.505,.605,.245,.20,'Monza Fastest Race Lap (seconds)',left=.03); m=fl[fl.raceId.isin(ra[ra.circuitId=='monza'].id)].groupby('year').timeMillis.min()/1000; a.plot(m,color=R,marker='.'); a.set_ylabel('Seconds')
a=ax(f,.755,.605,.24,.20,'Median Pit-Lane Time (seconds)',left=.03); pm=ps.groupby('year').timeMillis.median()/1000; a.bar(pm.index,pm,color=N)
gp=win.gridPositionNumber.dropna(); donut(f,(.505,.41,.245,.195),'Wins by Starting Grid Slot',['Pole','2nd','3rd','4th–6th','7th or lower'],[int((gp==1).sum()),int((gp==2).sum()),int((gp==3).sum()),int(gp.between(4,6).sum()),int((gp>=7).sum())],f'{len(gp):,}\nwins')
a=ax(f,.755,.41,.24,.195,'Qualifying vs Average Finish',left=.03)
m2=q[['raceId','driverId','positionNumber']].dropna().merge(fin[['raceId','driverId','positionNumber']],on=['raceId','driverId'],suffixes=('q','f'))
av=m2[m2.positionNumberq<=20].groupby('positionNumberq').positionNumberf.mean(); a.scatter(av.index,av,color=R,s=14); a.set_title('x = qualifying position',fontsize=6.5,color=N,pad=1); a.set_ylabel('Avg finish')
rows=[]
for c in hosted.head(10).index:
    x=ra[ra.circuitId==c]; w=win[win.raceId.isin(x.id)]
    rows.append([K(c),len(x),f'{x.year.min()}–{x.year.max()}',w.driverId.nunique(),f'{w.gridPositionNumber.dropna().eq(1).mean():.0%}'])
dc=(ra.year//10*10).value_counts().sort_index()
a=ax(f,.005,.005,.33,.40,'Historical Race Growth by Decade',left=.03); a.bar_label(a.bar([f'{d}s' for d in dc.index],dc,color=R),fontsize=7); a.set_ylabel('Grands Prix (2020s: to 2025)')
table(f,(.34,.005,.325,.40),'Circuit Performance Comparison',['Circuit','GPs','Years','Winners','Pole wins'],rows,[.38,.1,.24,.14,.14])
a=ax(f,.67,.005,.325,.40,'Constructor Performance Trend (points)',left=.03); trend(a,cs,pd.Index(s.constructorId.head(5),name='constructorId'),T)
with PdfPages('report/F1_Sports_Analytics_Report.pdf') as pdf:
    for i,(f,n) in enumerate(zip(p,['overview','driver_analysis','constructor_analysis','trends_analysis'])):
        pdf.savefig(f,facecolor=O); f.savefig(f'dashboard_screenshots/page{i+1}_{n}.png',dpi=110,facecolor=O)
pole=win.gridPositionNumber.dropna().eq(1).mean()
F=[f'{len(ra)} World Championship races, 1950-2025 (includes Indianapolis 500, 1950-60).',f'{D(dw.index[0])} leads driver wins: {dw.iloc[0]}.',f'{D(dp.index[0])} leads podiums: {dp.iloc[0]}.',f'{T(cw.index[0])} leads constructor wins: {cw.iloc[0]}.',f'{T(ct.index[0])} has the most constructors titles: {ct.iloc[0]}.',f'Pole-position starters supplied {pole:.1%} of winning entries with a recorded grid slot.',f'{K(hosted.index[0])} hosted the most races: {hosted.iloc[0]}.',f'{D(fl.driverId.value_counts().index[0])} has the most fastest laps: {fl.driverId.value_counts().iloc[0]}.',f'{D(s25.driverId.iloc[0])} is the 2025 drivers champion, {s25.points.iloc[0]:g} points.',f'{T(s.constructorId.iloc[0])} topped the 2025 constructors standings, {s.points.iloc[0]:g} points.']
open('reports/analytical_findings.md','w').write('\n'.join(f'{i}. {x}' for i,x in enumerate(F,1)))
print(*F,sep='\n')

import sqlite3
db=sqlite3.connect(':memory:'); rr.to_sql('r',db); cs.to_sql('cs',db); ds.to_sql('ds',db)
checks={'Races':('select count(distinct raceId) from r',len(ra)),'Drivers':('select count(distinct driverId) from r',rr.driverId.nunique()),
'Constructors':('select count(distinct constructorId) from r',rr.constructorId.nunique()),
'Driver win credits':('select count(*) from (select distinct raceId,driverId from r where positionNumber=1)',dw.sum()),
'Driver podiums':('select count(*) from (select distinct raceId,driverId from r where positionNumber<=3)',dp.sum()),
'Driver points':('select sum(points) from ds',dpt.sum()),'Constructor points':('select sum(points) from cs',cpt.sum()),
'Constructor titles':('select count(*) from cs where championshipWon=1',ct.sum()),'Driver-laps':('select sum(laps) from r',rr.laps.sum())}
out=[]
for k,(sql,v) in checks.items():
    x=db.execute(sql).fetchone()[0]; out.append(f'- {k}: SQL {x:,.0f} / dashboard {v:,.0f} {"OK" if abs(x-v)<.01 else "MISMATCH"}')
open('reports/kpi_checks.md','w').write('\n'.join(out)); print(*out,sep='\n')
