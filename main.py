from pathlib import Path
import json
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ConfigDict

ROOT = Path(__file__).resolve().parent
lines = (ROOT / 'data.js').read_text().splitlines()
DATA = json.loads(lines[0].removeprefix('const DATA=').removesuffix(';'))
MODEL = json.loads(lines[1].removeprefix('const MODEL=').removesuffix(';'))
INSTITUTIONS = json.loads((ROOT / 'institutions.json').read_text())
app = FastAPI(title='iCAPP | Intelligent College Application', version='1.4.0')

class Profile(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    gpa: float = Field(ge=0, le=4)
    budget: float = Field(ge=0, le=1000000)
    major: Literal['Computer Science','Business','Nursing','Engineering','Education','Biology']
    state: Literal['Texas','Louisiana','Oklahoma','Anywhere']
    size: float = Field(ge=0, le=1000000)
    transfer: bool

@app.get('/', include_in_schema=False)
def home():
    return FileResponse(ROOT/'index.html')

@app.get('/data.js', include_in_schema=False)
def data_js():
    return FileResponse(ROOT/'data.js', media_type='application/javascript')

@app.get('/health')
def health():
    return {'status':'ok','institutions':len(DATA),'model':'KMeans','data_mode':'synthetic','verified_directory_count':len(INSTITUTIONS)}

@app.get('/api/model')
def model():
    return {'data_mode':'synthetic', **MODEL}

@app.post('/api/recommend')
def recommend(p: Profile):
    results=[]
    for s in DATA:
        failures=[]
        if p.major not in s['major']: failures.append('Program unavailable')
        if s['gpa']>p.gpa: failures.append('Below fictional GPA requirement')
        if p.transfer and not s['transfer']: failures.append('Transfer unavailable')
        if s['cost']>p.budget: failures.append('Above tuition budget')
        z=[(v-m)/scale for v,m,scale in zip([s['cost'],s['size'],s['grad']],MODEL['mean'],MODEL['scale'])]
        cluster=min(range(len(MODEL['centers'])),key=lambda i:sum((a-b)**2 for a,b in zip(z,MODEL['centers'][i])))
        components=[30*max(0,1-s['cost']/p.budget) if p.budget else 0,30*int(p.state in ('Anywhere',s['state'])),20*(1 if not p.size else max(0,1-abs(s['size']-p.size)/max(p.size,s['size']))),20*s['grad']]
        results.append({**s,'cluster':cluster,'failures':failures,'components':components,'score':int(sum(components)+0.5)})
    return {'data_mode':'synthetic','results':sorted(results,key=lambda s:(len(s['failures']),-s['score'],s['id']))}

@app.get('/api/institutions')
def institutions(q: str = ''):
    query = q.strip().casefold()
    return {'data_mode':'official_source_directory','results':[s for s in INSTITUTIONS if not query or query in ' '.join([s['name'],s['city'],s['type']]).casefold()], 'warning':'Discovery only. Unknown tuition, GPA, deadlines and programs are not eligibility decisions.'}

class CostProfile(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    budget: float = Field(ge=0, le=1000000)
    residency: Literal['resident','out_of_district','nonresident']

@app.post('/api/compare-costs')
def compare_costs(p: CostProfile):
    results = []
    for school in INSTITUTIONS:
        cost = school['academic_cost']
        key = p.residency if p.residency in cost else 'resident'
        low, high = cost[key]
        status = 'within_budget' if high <= p.budget else 'above_budget_before_aid' if low > p.budget else 'range_overlaps_budget'
        results.append(dict(name=school['name'], city=school['city'], minimum=low, maximum=high, status=status, source=cost['source'], year=cost['year'], basis=cost['basis'], admissions=school['url'], residency_basis=key))
    return {'method':'deterministic budget comparison, not machine learning or eligibility','results':sorted(results,key=lambda s:s['maximum']), 'warning':'Published academic charges before aid; verify residency, program, fees and personal net price. No school is excluded.'}
