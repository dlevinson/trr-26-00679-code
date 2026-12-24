from archive_paths import work_root
import pandas as pd
p=work_root()
r=pd.read_csv(p/'reconstructed_model_results.csv').set_index(['setting','test'])
targets=pd.read_csv(p/'expected_coefficients.csv',dtype={'reported':str})
rows=[]
for x in targets.to_dict('records'):
    value=float(r.loc[(x['setting'],x['test']),'beta'])
    rows.append(dict(**x,reconstructed=value,within_reported_precision=abs(value-float(x['reported']))<=float(x['rounding_tolerance'])))
d=pd.DataFrame(rows);d.to_csv(p/'reported_coefficient_comparison.csv',index=False)
if not d.within_reported_precision.all():raise AssertionError(d[~d.within_reported_precision].to_string())
print(f"{len(d)}/{len(d)} bivariate slopes reproduce to reported precision.")
