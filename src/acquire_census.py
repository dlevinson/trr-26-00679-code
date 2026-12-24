"""Retrieve small ACS 1-year bulk sequences from the Census Bureau, checkpointing each URL."""
from pathlib import Path
import urllib.request,urllib.parse,re,json,hashlib,csv,concurrent.futures,time
from datetime import datetime,timezone
from archive_paths import data_root
ROOT=data_root()
OUT=ROOT/'census';OUT.mkdir(exist_ok=True)
BASE='https://www2.census.gov/programs-surveys/acs/summary_file/'
def fetch(url,name):
 p=OUT/name
 if p.exists() and p.stat().st_size>0:return p
 for attempt in range(3):
  try:
   with urllib.request.urlopen(url,timeout=40) as r:b=r.read()
   q=p.with_suffix(p.suffix+'.part');q.write_bytes(b);q.replace(p)
   meta=dict(url=url,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),retrieved=datetime.now(timezone.utc).date().isoformat())
   (OUT/(name+'.json')).write_text(json.dumps(meta)+'\n')
   return p
  except Exception:
   if attempt==2:raise
   time.sleep(1)
def year(yr):
 base=BASE+f'{yr}/'
 if yr<=2012: doc='documentation/1_year/user_tools/'
 else:doc='documentation/user_tools/'
 try:
  if doc.endswith('txt'):lookup=fetch(base+doc,f'lookup{yr}.txt')
  else:
   h=fetch(base+doc,f'doc{yr}.html').read_text()
   links=re.findall(r'href="([^"]+)"',h)
   names=[x for x in links if x.endswith('.txt') and ('Lookup' in x or 'lookup' in x)]
   names=sorted(names,key=lambda x:('1yr' not in x,'1YR' not in x))
   assert names,(yr,links)
   lookup=fetch(urllib.parse.urljoin(base+doc,names[0]),f'lookup{yr}.txt')
  rows=list(csv.reader(lookup.read_text(errors='replace').splitlines()))
  table={r[1]:(int(r[2]),int(r[4])) for r in rows if len(r)>5 and r[1] in ['B01001','B08301'] and r[3].strip() in ['', '.'] and r[4].isdigit()}
  assert len(table)==2,(yr,table)
 except Exception as e:
  return {'year':yr,'error':repr(e)}
 items=[]
 for state,abbr in [('Pennsylvania','pa'),('California','ca'),('Wyoming','wy')]:
  urlbase=base+f'data/1_year_seq_by_state/{state}/'
  for seq in ([table['B01001'][0],table['B08301'][0]] if abbr=='pa' else [table['B01001'][0]]):
   name=f'{yr}1{abbr}{seq:04d}000.zip';fetch(urlbase+name,name)
  geo=f'g{yr}1{abbr}.csv';fetch(urlbase+geo,geo)
 print('Completed ACS',yr,table,flush=True)
 return {'year':yr,'tables':table}
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: results=list(ex.map(year,range(2010,2020)))
 (ROOT/'census_acquisition.json').write_text(json.dumps(results,indent=2)+'\n')
 print(json.dumps(results),flush=True)
