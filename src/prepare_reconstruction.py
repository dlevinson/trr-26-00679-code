from pathlib import Path
import csv,json,zipfile,re
import numpy as np,pandas as pd
from archive_paths import work_root
ROOT=work_root()
annual=[]
acq=json.loads((ROOT/'census_acquisition.json').read_text())
for item in acq:
 if 'tables' not in item:continue
 yr=item['year'];tables=item['tables']
 for abbr in ['pa','ca','wy']:
  g=list(csv.reader((ROOT/'census'/f'g{yr}1{abbr}.csv').read_text(errors='replace').splitlines()))
  geo={r[4]:r for r in g}
  values={}
  for table,(seq,start) in tables.items():
   if abbr!='pa' and table!='B01001':continue
   z=zipfile.ZipFile(ROOT/'census'/f'{yr}1{abbr}{seq:04d}000.zip');f=next(x for x in z.namelist() if x.startswith('e'))
   for r in csv.reader(z.open(f).read().decode().splitlines()):
    gr=geo[r[5]]
    if gr[2] not in ['040','050'] or gr[3]!='00':continue
    geoid=next(x for x in gr if re.match(r'^(040|050)00US\d+$',x))
    name=gr[gr.index(geoid)+1]
    val=values.setdefault(geoid,dict(year=yr,abbr=abbr,geoid=geoid,unit=name.split(' County')[0]))
    rawcells=r[start-1:start-1+(49 if table=='B01001' else 21)]
    if any(not x.strip() for x in rawcells):continue
    cells=np.array([float(x) for x in rawcells])
    if table=='B01001':
     val['population']=cells[0];val['population_15plus']=cells[0]-cells[[2,3,4,26,27,28]].sum()
    else:
     val['workers']=cells[0];val['walkers']=cells[18];val['homeworkers']=cells[20];val['d_totalworkers']=cells[18]/cells[0];val['d_travellers']=cells[18]/(cells[0]-cells[20])
  annual.extend(values.values())
a=pd.DataFrame(annual);a.to_csv(ROOT/'public_acs_annual.csv',index=False)
a['period']=(a.year-2010)//2+1
b=a.groupby(['abbr','geoid','unit','period'],as_index=False).mean(numeric_only=True)
b.to_csv(ROOT/'public_acs_biennial.csv',index=False)
# Historical ONS population series, all persons, government office regions.
x=pd.read_excel(ROOT/'ons_regions_1971_2019.xlsx',sheet_name='Table 4',header=None)
year=None;en=[];names={'East':'East of England','Yorkshire and The Humber':'Yorkshire and the Humber'}
for _,r in x.iterrows():
 if isinstance(r[0],(float,int)) and 1990<r[0]<2020:year=int(r[0])
 if isinstance(r[0],str) and r[0].startswith('E12') and year and year>=2010:
  en.append(dict(year=year,unit=names.get(r[1],r[1]),population=float(r[2])))
en=pd.DataFrame(en);en.to_csv(ROOT/'public_ons_annual.csv',index=False);en['period']=(en.year-2010)//2+1
enb=en.groupby(['unit','period'],as_index=False).population.mean()
# NTS rolling two-year estimates ending in nominal years. Match observed transformation.
n=pd.read_excel(ROOT/'nts0318.ods',sheet_name='NTS0318a_trips',header=5)
n['year']=n.Year.str.extract(r'to (\d{4})').astype(float)
n['d']=pd.to_numeric(n.iloc[:,2],errors='coerce')/pd.to_numeric(n['All modes'],errors='coerce')
n=n[(n.year>=2010)&(n.year<=2019)].copy();n['period']=((n.year-2010)//2+1).astype(int)
nb=n.groupby(['Region of residence','period'],as_index=False).d.mean().rename(columns={'Region of residence':'unit','d':'d_public'})
enb=enb.merge(nb,on=['unit','period']);enb.to_csv(ROOT/'public_england_biennial.csv',index=False)
v=pd.read_csv(ROOT/'plot_derived_levels.csv');out=[]
for setting,g in v.groupby('setting'):
 if setting=='penn':
  g=g.merge(b[b.abbr=='pa'][['unit','period','population','d_totalworkers','d_travellers']],on=['unit','period'])
  for d in ['d_totalworkers','d_travellers']:print(setting,d,'MAX deviation',abs(g.d-g[d]).max())
  # Verify min-max marker-size normalization, independently using actual populations.
  g['w_public']=g.population
  g['marker_expected']=50+450*(g.population-g.population.min())/(g.population.max()-g.population.min())
  print(setting,'marker max error',abs(g.relative_weight-g.marker_expected).max())
 elif setting in ['ksi','england']:
  g=g.merge(enb,on=['unit','period']);g['w_public']=g.population
  g['marker_expected']=50+450*(g.population-g.population.min())/(g.population.max()-g.population.min())
  print(setting,'NTS MAX deviation',abs(g.d-g.d_public).max(),'marker max error',abs(g.relative_weight-g.marker_expected).max())
 else:
  z=b[(b.abbr.isin(['ca','wy']))&(b.geoid.str.startswith('040'))]
  lo=z.population_15plus.min();hi=z.population_15plus.max()
  g['w_public']=(g['relative_weight']-50)/450*(hi-lo)+lo
 out.append(g)
pd.concat(out).to_csv(ROOT/'reconstructed_levels.csv',index=False)
