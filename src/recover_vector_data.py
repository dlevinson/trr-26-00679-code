"""Recover plotted coordinates and relative area weights; not an independent raw-data reconstruction."""
from pathlib import Path
import json, math
import numpy as np
import pandas as pd
import pymupdf
import statsmodels.api as sm
from archive_paths import work_root
ROOT=work_root()
BASE=ROOT/'source_figures'
pa='Allegheny,Berks,Bucks,Chester,Cumberland,Dauphin,Delaware,Erie,Lackawanna,Lancaster,Lehigh,Luzerne,Montgomery,Northampton,Philadelphia,York'.split(',')
en='North East,North West,Yorkshire and the Humber,East Midlands,West Midlands,East of England,London,South East,South West'.split(',')
us='Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,District of Columbia,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming'.split(',')
settings={'penn':(pa,.01,.10,1e-5,1e-4),'ksi':(en,.2,.34,7.5e-5,2e-4),'england':(en,.2,.34,3e-6,9e-6),'us':(us,0,.14,0,4e-5)}
rows=[]
for setting,(units,xmin,xmax,ymin,ymax) in settings.items():
 p=pymupdf.open(BASE/f'base{setting}.pdf')[0]
 paths=p.get_drawings(); box=paths[1]['rect']
 for k,path in enumerate(paths[2:2+5*len(units)]):
  t=k//len(units); unit=units[k%len(units)]; b=path['rect']
  # Matplotlib marker normalizations: o, s, D, p, v.
  widths=[1,1,math.sqrt(2),math.sin(2*math.pi/5),1]
  s=b.width/widths[t]
  cx=(b.x0+b.x1)/2
  cy=b.y0+s/2 if t==3 else (b.y0+b.y1)/2
  x=xmin+(cx-box.x0)/box.width*(xmax-xmin)
  y=ymax-(cy-box.y0)/box.height*(ymax-ymin)
  rows.append(dict(setting=setting,unit=unit,period=t+1,d=x,z=y,relative_weight=s*s))
df=pd.DataFrame(rows)
df.to_csv(ROOT/'plot_derived_levels.csv',index=False,float_format='%.12g')
