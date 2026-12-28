"""Clean the F1DB CSVs, export processed data, build and query a SQLite database."""
import pandas as pd, sqlite3, os, re
os.makedirs('data/processed',exist_ok=True)
if os.path.exists('data/f1.db'): os.remove('data/f1.db')
db=sqlite3.connect('data/f1.db'); db.execute('PRAGMA foreign_keys=ON'); db.executescript(open('sql/schema.sql').read())
files={'drivers':'drivers','constructors':'constructors','circuits':'circuits','races':'races','results':'races-race-results','qualifying':'races-qualifying-results','pit_stops':'races-pit-stops','driver_standings':'seasons-driver-standings','constructor_standings':'seasons-constructor-standings'}
dic=[]
for t,f in files.items():
    d=pd.read_csv(f'data/raw/f1db-{f}.csv',low_memory=False)
    if 'year' in d: d=d[d.year<=2025]
    cols=[r[1] for r in db.execute(f'PRAGMA table_info({t})')]
    d=d[cols].drop_duplicates()
    d.to_csv(f'data/processed/{t}.csv',index=False); d.to_sql(t,db,if_exists='append',index=False)
    dic+=[(t,c,str(d[c].dtype),int(d[c].isna().sum()),len(d)) for c in cols]
db.commit()
pd.DataFrame(dic,columns=['table','column','type','missing','rows']).to_excel('data/data_dictionary.xlsx',index=False)
print('foreign key violations:',len(db.execute('PRAGMA foreign_key_check').fetchall()))
for q in open('sql/analytical_queries.sql').read().split(';'):
    if q.strip(): print(q.strip().split('\n')[0],db.execute(q).fetchall()[:3])
