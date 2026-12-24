from pathlib import Path
import pandas as pd,numpy as np,json,statsmodels.api as sm
from archive_paths import work_root
p=work_root()
out=[]
for code,col in [('PED_DEATH_COUNT','fatalities'),('PED_SUSP_SERIOUS_INJ_COUNT','serious_injuries')]:
 q=json.loads((p/(code+'_response.json')).read_text())['QueryReport']['query_report_data']
 rows=[]
 for row in q['rows']:
  for yr in range(2010,2020):rows.append(dict(unit=row['1'].title(),year=yr,**{col:int(row[str(yr-2010+2)])}))
 out.append(pd.DataFrame(rows))
a=out[0].merge(out[1],on=['unit','year']);a['ksi']=a.fatalities+a.serious_injuries
acs=pd.read_csv(p/'public_acs_annual.csv');a=a.merge(acs[acs.geoid.str.startswith('050')],on=['unit','year']);a['z_public']=a.ksi/a.population;a['period']=(a.year-2010)//2+1
a.to_csv(p/'public_pennsylvania_annual.csv',index=False)
b=a.groupby(['unit','period'],as_index=False)[['z_public','d_totalworkers','population']].mean();v=pd.read_csv(p/'plot_derived_levels.csv');r=v[v.setting=='penn'].merge(b,on=['unit','period']);r['rate_difference']=r.z_public-r.z;r.to_csv(p/'public_pennsylvania_plot_comparison.csv',index=False)
print('Max casualty-rate deviation',r.rate_difference.abs().max());print(r.loc[r.rate_difference.abs().nlargest(3).index,['unit','period','z','z_public','rate_difference']].to_string(index=False))
q=b.pivot(index='unit',columns='period',values=['z_public','d_totalworkers','population']);d=q.d_totalworkers.values;z=q.z_public.values;w=q.population.values;dd=np.diff(d,axis=1);dz=np.diff(z,axis=1)
models={ 'levels':(z.ravel(),d.ravel(),w.ravel()), 'log_levels':(np.log(z).ravel(),np.log(d).ravel(),w.ravel()),'contemporaneous':(dz.ravel(),dd.ravel(),w[:,1:].ravel()),'lag1':(dd[:,1:].ravel(),dz[:,:3].ravel(),((w[:,1:4]+w[:,2:5])/2).ravel()),'lag2':(dd[:,2:].ravel(),dz[:,:2].ravel(),((w[:,2:4]+w[:,3:5])/2).ravel())}
rs=[]
for test,(y,x,weights) in models.items():
 f=sm.WLS(y,sm.add_constant(x),weights=weights).fit();rs.append(dict(test=test,n=int(f.nobs),alpha=float(f.params[0]),beta=float(f.params[1]),se=float(f.bse[1]),t=float(f.tvalues[1]),p=float(f.pvalues[1]),r2=float(f.rsquared)))
pd.DataFrame(rs).to_csv(p/'public_pennsylvania_model_results.csv',index=False);print(pd.DataFrame(rs).to_string(index=False))

cp=[]
for lag in [1,2]:
 X=sm.add_constant(np.column_stack([dz[:,2-lag:4-lag].ravel()]+[dd[:,2-k:4-k].ravel() for k in range(1,lag+1)]))
 f=sm.WLS(dd[:,2:].ravel(),X,weights=w[:,3:5].ravel()).fit()
 cp.append(dict(lag=lag,n=int(f.nobs),beta=float(f.params[1]),t=float(f.tvalues[1]),p=float(f.pvalues[1])))
pd.DataFrame(cp).to_csv(p/'public_pennsylvania_conditional_results.csv',index=False)
print(pd.DataFrame(cp).to_string(index=False))
