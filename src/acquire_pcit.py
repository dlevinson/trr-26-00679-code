"""Public PCIT aggregate query; no authenticated or private endpoint is used."""
from pathlib import Path
import urllib.request,urllib.parse,json,concurrent.futures
from archive_paths import data_root
p=data_root()
names='Allegheny,Berks,Bucks,Chester,Cumberland,Dauphin,Delaware,Erie,Lackawanna,Lancaster,Lehigh,Luzerne,Montgomery,Northampton,Philadelphia,York'.upper().split(',')
cat=json.loads((p/'pcit_counties.json').read_text());selected=[x for x in cat if x['county'] in names]
base=dict(fromDate=2010,toDate=2019,crashFromDate='20100101',crashToDate='20191231',participatingDistrict='',districtCodes=[],districtNames=[],analysis='PERSON',county=[x['id'] for x in selected],countyDesc=[x['county'] for x in selected],munic=[],municNames=[],queryID='',aumSchoolDistrict=[],aumSchoolDistrictNum=[],schoolDistrictNames=[],params=[],paramsColNames=[],selectedCharSubTypes=[],characteristicsWarnings='',selectedCharsDesc='',showFCPlus=True,groupColumns=['county_name'],groupColumnsDesc=['county'],groupAddColumns=[],groupAddColumnsInd=[],groupAddColumnsDesc=[],groupAddColumnOriginalDesc=[],groupPivotColumns=['CRASH_YEAR','CRN'],groupPivotColumnsDesc=['CRASH_YEAR','CRN'],groupDates=['01/01/2010','12/31/2019'],orderBy=['county'],rowspan=['0','0'],countyRadio='countyRow',districtRadio='districtRow',municipalityRadio='municipalityRow',yearsRadio='yearColumn',groupDisplayColumnOptions=[],ifAdvanceQuery=False,listOfAdvanceCharsList=[],firstListCharsCondition=' AND ',secondListCharsCondition=' AND ',thirdListCharsCondition=' AND ',charCondition1=' AND ',charCondition2=' AND ',formedFCQuery='')
def get(code):
 params=base.copy();params['analysisSubtypeId']=code;params['analysisSubtypeName']='Pedestrian Death Count' if 'DEATH' in code else 'Pedestrian Suspected Serious Injury Count'
 data=urllib.parse.urlencode(dict(locArray=json.dumps(params),expandClicked='false')).encode()
 (p/(code+'_request.json')).write_text(json.dumps(params,indent=2)+'\n')
 try:
  req=urllib.request.Request('https://crashinfo.penndot.pa.gov/PCIT/rest/reportTable',data=data)
  b=urllib.request.urlopen(req,timeout=55).read();(p/(code+'_response.json')).write_bytes(b);return code,len(b),b[:200]
 except Exception as e:return code,str(e)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 for row in ex.map(get,['PED_DEATH_COUNT','PED_SUSP_SERIOUS_INJ_COUNT']):print(row,flush=True)
