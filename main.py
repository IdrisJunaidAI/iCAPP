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
app = FastAPI(title='iCAPP | Intelligent College Application', version='1.6.0')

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

from fastapi import Query
CATALOG_PATH = ROOT / 'scorecard_catalog.json'
import logging, os, threading, time
from import_scorecard import import_public_catalog, validate

log = logging.getLogger('uvicorn.error')
CATALOG = None
if CATALOG_PATH.exists():
    try:
        CATALOG = validate(json.loads(CATALOG_PATH.read_text(encoding='utf-8')))
    except Exception:
        log.exception('iCAPP cached national catalog invalid; will rebuild')
IMPORT_STATE = 'ready' if CATALOG else 'not_started'
IMPORT_LOCK = threading.Lock()
LAST_ATTEMPT = 0.0

def _load_national_catalog():
    global CATALOG, IMPORT_STATE
    try:
        CATALOG = import_public_catalog(CATALOG_PATH)
        IMPORT_STATE = 'ready'
        log.info('iCAPP national catalog ready: %s institutions', len(CATALOG['institutions']))
    except Exception:
        IMPORT_STATE = 'failed'
        log.exception('iCAPP national import failed; Texas and synthetic features remain available')

def ensure_national_import():
    global IMPORT_STATE, LAST_ATTEMPT
    if os.getenv('ICAPP_DISABLE_AUTO_IMPORT') == '1':
        return
    with IMPORT_LOCK:
        if CATALOG is not None or IMPORT_STATE == 'importing':
            return
        if LAST_ATTEMPT and time.monotonic()-LAST_ATTEMPT < 900:
            return
        IMPORT_STATE = 'importing'
        LAST_ATTEMPT = time.monotonic()
        threading.Thread(target=_load_national_catalog, name='icapp-scorecard-import', daemon=True).start()

@app.on_event('startup')
def prepare_national_catalog():
    ensure_national_import()


@app.get('/api/national/status')
def national_status():
    ensure_national_import()
    catalog = CATALOG
    return {'ready': catalog is not None, 'import_state':IMPORT_STATE, 'count':len(catalog['institutions']) if catalog else 0,
            'nursing_count':sum(bool(s['nursing']) for s in catalog['institutions']) if catalog else 0,
            'jurisdictions':len({s['state'] for s in catalog['institutions']}) if catalog else 0,
            'institution_release':catalog['institution_release'] if catalog else None,
            'field_release':catalog['field_release'] if catalog else None,
            'institution_sha256':catalog.get('institution_sha256') if catalog else None,
            'field_sha256':catalog.get('field_sha256') if catalog else None,
            'provider':catalog.get('provider','College Scorecard') if catalog else None, 'tuition_year':catalog.get('tuition_year') if catalog else None, 'source':catalog['source'] if catalog else 'https://collegescorecard.ed.gov/data/'}

@app.get('/api/national/search')
def national_search(q: str = Query('',max_length=120), state: str = Query('',max_length=2),
                    category: Literal['all','associate','bachelor','nursing']='all',
                    budget: float | None = Query(None,ge=0,le=1000000),
                    residency: Literal['in','out']='in',
                    page: int = Query(1,ge=1,le=10000), limit: int = Query(25,ge=1,le=100)):
    ensure_national_import()
    if not CATALOG:
        raise HTTPException(503, 'National data '+IMPORT_STATE+'. Texas discovery is available; retry nationwide search later.',headers={'Retry-After':'60'})
    q=q.strip().casefold()
    key='tuition_in' if residency=='in' else 'tuition_out'
    matches=[]
    for s in CATALOG['institutions']:
        if state and s['state']!=state.upper(): continue
        if q and q not in (s['name']+' '+s['city']).casefold(): continue
        if category=='associate' and (s.get('level')!='2' if s.get('level') is not None else s['predominant']!='2'): continue
        if category=='bachelor' and (s.get('level')!='1' if s.get('level') is not None else s['predominant']!='3'): continue
        if category=='nursing' and not s['nursing']: continue
        tuition=s[key]
        status='not_requested' if budget is None else 'unknown' if tuition is None else 'within_published_budget' if tuition<=budget else 'above_before_aid'
        matches.append({**s,'budget_status':status})
    if budget is not None:
        order={'within_published_budget':0,'above_before_aid':1,'unknown':2}
        matches.sort(key=lambda s:(order[s['budget_status']],s[key] if s[key] is not None else float('inf'),s['name']))
    start=(page-1)*limit
    return {'total':len(matches),'page':page,'limit':limit,'results':matches[start:start+limit],
            'provider':CATALOG.get('provider','College Scorecard'),'tuition_year':CATALOG.get('tuition_year'),'institution_release':CATALOG['institution_release'],'field_release':CATALOG['field_release'],'warning':'Historical federal tuition, not individual net price. Nursing awards do not establish current approval or accreditation.'}

from real_ml import fingerprint, raw_features, vector, segment, similar
REAL_MODEL_PATH = ROOT / 'real_model.json'
REAL_MODEL = None
if REAL_MODEL_PATH.exists() and CATALOG:
    try:
        candidate = json.loads(REAL_MODEL_PATH.read_text())
        if candidate['catalog_sha256'] == fingerprint(CATALOG):
            REAL_MODEL = candidate
        else:
            log.warning('Real ML model fingerprint does not match catalog; inference disabled.')
    except Exception:
        log.exception('Real ML artifact invalid; inference disabled.')

@app.get('/api/real/model')
def real_model_info():
    if REAL_MODEL is None:
        return {'ready':False,'reason':'A matching trained model artifact is not yet available. National discovery remains available.'}
    return {'ready':True,**REAL_MODEL}

@app.get('/api/real/similar')
def real_similar(id: str = Query(...,pattern=r'^\d{1,12}$'), state: str = Query('',max_length=2),
                 category: Literal['all','associate','bachelor','nursing']='all',
                 same_level: bool = True, limit: int = Query(10,ge=1,le=50)):
    if REAL_MODEL is None or CATALOG is None:
        raise HTTPException(503,'Real ML artifact not available for this catalog.')
    try:
        return {**similar(CATALOG,REAL_MODEL,id,category,state.upper(),limit,same_level),
                'tuition_year':REAL_MODEL['tuition_year'],'model_version':REAL_MODEL['version']}
    except KeyError:
        raise HTTPException(404,'Institution not found')
    except ValueError as exc:
        raise HTTPException(422,str(exc))
