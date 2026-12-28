import pandas as pd
L=lambda n:pd.read_csv(f'data/raw/f1db-{n}.csv',low_memory=False)
ra,r,f=L('races'),L('races-race-results'),L('races-fastest-laps')
d,c=L('drivers').set_index('id'),L('constructors').set_index('id')
o=[]
for n,x,k in [('races year+round',ra,['year','round']),('result rows',r,['raceId','positionDisplayOrder']),('driver ids',d.reset_index(),['id']),('driver names',d.reset_index(),['name'])]:
    o.append(f'- Duplicate {n}: {int(x.duplicated(k).sum())}')
p=r[r.year<=2025]
o.append(f'- Repeated driver within a race (1950-2025, shared or multiple cars): {int(p.duplicated(["raceId","driverId"]).sum())}')
w=p[p.positionNumber==1].drop_duplicates(['raceId','driverId']); s=w[w.raceId.duplicated(keep=False)].merge(ra[['id','officialName']],left_on='raceId',right_on='id')
o.append(f'- Win credits {len(w)} minus races {p.raceId.nunique()} = {len(w)-p.raceId.nunique()}; shared-win races:')
o+=[f'  - {y}: {", ".join(d.name[i] for i in g.driverId)}' for (y,_),g in s.groupby(['year','raceId'])]
q=f[(f.year<=2025)&(f.positionNumber==1)]
o.append(f'- Fastest-lap records {len(q)}; races covered {q.raceId.nunique()}')
# compare with F1DB's own career totals (all seasons)
st=r[~r.positionText.isin(['DNQ','DNPQ','DNP','DNS','EX'])].drop_duplicates(['raceId','driverId'])
for label,col,calc in [('starts','totalRaceStarts',st.driverId.value_counts()),('wins','totalRaceWins',st[st.positionNumber==1].driverId.value_counts()),('fastest laps','totalFastestLaps',f[f.positionNumber==1].drop_duplicates(['raceId','driverId']).driverId.value_counts())]:
    a=calc.reindex(d.index).fillna(0); bad=a[a!=d[col]]
    o.append(f'- Driver {label} vs F1DB totals: {len(bad)} differ '+str([(i,int(v),int(d[col][i])) for i,v in bad.head(4).items()]))
a=r[r.positionNumber==1].drop_duplicates(['raceId','constructorId']).constructorId.value_counts().reindex(c.index).fillna(0)
o.append(f'- Constructor wins vs F1DB totals: {int((a!=c.totalRaceWins).sum())} differ')
open('reports/data_quality_report.md','w').write('\n'.join(o)); print('\n'.join(o))
