from pathlib import Path
import pandas as pd,numpy as np,json,statsmodels.api as sm
from archive_paths import work_root
p=work_root();v=pd.read_csv(p/'reconstructed_levels.csv');out=[]
def fit(setting,test,y,x,w):
 f=sm.WLS(np.array(y),sm.add_constant(np.array(x)),weights=np.array(w)).fit()
 r=dict(setting=setting,test=test,n=int(f.nobs),alpha=float(f.params[0]),beta=float(f.params[1]),se=float(f.bse[1]),t=float(f.tvalues[1]),p=float(f.pvalues[1]),r2=float(f.rsquared));out.append(r)
 print(setting,test, ' '.join(f'{k}={x:.9g}' for k,x in r.items() if isinstance(x,(int,float))))
for s,g in v.groupby('setting'):
 q=g.pivot(index='unit',columns='period',values=['d','z','w_public'])
 d=q.d.values;z=q.z.values;w=q.w_public.values
 fit(s,'levels',z.ravel(),d.ravel(),w.ravel());fit(s,'log_levels',np.log(z).ravel(),np.log(d).ravel(),w.ravel())
 dd=np.diff(d,axis=1);dz=np.diff(z,axis=1)
 wc=w[:,1:] if s in ['penn','us'] else (w[:,:4]+w[:,1:])/2
 fit(s,'contemporaneous',dz.ravel(),dd.ravel(),wc.ravel())
 fit(s,'lag1',dd[:,1:].ravel(),dz[:,:3].ravel(),((w[:,1:4]+w[:,2:5])/2).ravel())
 fit(s,'lag2',dd[:,2:].ravel(),dz[:,:2].ravel(),((w[:,2:4]+w[:,3:5])/2).ravel())
pd.DataFrame(out).to_csv(p/'reconstructed_model_results.csv',index=False)
(p/'reconstructed_model_results.json').write_text(json.dumps(out,indent=2)+'\n')
