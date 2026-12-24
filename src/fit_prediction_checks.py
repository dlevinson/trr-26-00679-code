"""Explicit reconstruction of the existing selected-lag, own-history prediction checks."""
from pathlib import Path
import pandas as pd,numpy as np,statsmodels.api as sm,json
from archive_paths import work_root
p=work_root();v=pd.read_csv(p/'reconstructed_levels.csv');out=[]
for s,g in v.groupby('setting'):
 q=g.pivot(index='unit',columns='period',values=['d','z','w_public']);dd=np.diff(q.d.values,axis=1);dz=np.diff(q.z.values,axis=1);w=q.w_public.values
 for lag in [1,2]:
  X=sm.add_constant(np.column_stack([dz[:,2-lag:4-lag].ravel()]+[dd[:,2-k:4-k].ravel() for k in range(1,lag+1)]))
  f=sm.WLS(dd[:,2:].ravel(),X,weights=w[:,3:5].ravel()).fit()
  out.append(dict(setting=s,lag=lag,n=int(f.nobs),df_resid=int(f.df_resid),alpha=float(f.params[0]),beta=float(f.params[1]),se=float(f.bse[1]),t=float(f.tvalues[1]),p=float(f.pvalues[1]),r2=float(f.rsquared)))
pd.DataFrame(out).to_csv(p/'conditional_prediction_results.csv',index=False)
(p/'conditional_prediction_results.json').write_text(json.dumps(out,indent=2)+'\n')
print(pd.DataFrame(out)[['setting','lag','n','df_resid','t','p']].to_string(index=False))
