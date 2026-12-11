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
app = FastAPI(title='iCAPP | Intelligent College Application', version='3.0.0')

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

from program_intelligence import AWARDS, search as search_programs
PROGRAM_INDEX = None
try:
    if CATALOG:
        idx=json.loads((ROOT/'program_index.json').read_text(encoding='utf-8'))
        if idx['archive_sha256']==CATALOG.get('field_sha256'):
            PROGRAM_INDEX=idx
except (OSError,ValueError,KeyError):
    log.info('Academic program index not yet available')

@app.get('/api/programs/status')
def program_status():
    return {'ready':PROGRAM_INDEX is not None,'records':PROGRAM_INDEX['records'] if PROGRAM_INDEX else 0,'fields':len(PROGRAM_INDEX['groups']) if PROGRAM_INDEX else 0,'institutions':PROGRAM_INDEX['institution_count'] if PROGRAM_INDEX else 0,'release':PROGRAM_INDEX['release'] if PROGRAM_INDEX else None}

@app.get('/api/programs/search')
def program_search(q:str=Query(...,min_length=1,max_length=100),state:str=Query('',max_length=2),credential:str=Query('',max_length=2),page:int=Query(1,ge=1,le=10000),limit:int=Query(25,ge=1,le=100)):
    if not PROGRAM_INDEX or not CATALOG:raise HTTPException(503,'Program index not yet available.')
    if credential and credential not in AWARDS:raise HTTPException(422,'Invalid award level')
    return search_programs(PROGRAM_INDEX,CATALOG,q,state.upper(),credential,page,limit)

RESOURCE_GUIDE = [
    {'topic':'funding','name':'Federal Student Aid FAFSA','url':'https://studentaid.gov/h/apply-for-aid/fafsa','action':'Review FAFSA instructions and confirm your school and award-year requirements.'},
    {'topic':'funding','name':'Federal Student Aid scholarship guidance','url':'https://studentaid.gov/articles/scholarship-tips/','action':'Research scholarship requirements and deadlines directly; do not assume eligibility.'},
    {'topic':'transfer','name':'Federal Student Aid transfer resources','url':'https://studentaid.gov/resources/transfer-students','action':'Request an official credit evaluation from the receiving institution; update aid information as applicable.'},
    {'topic':'nursing','name':'ACEN program directory','url':'https://www.acenursing.org/search-programs','action':'Verify accreditation of the exact nursing program and campus.'},
    {'topic':'nursing','name':'CCNE program directory','url':'https://www.aacnnursing.org/ccne-accreditation/current-accreditation-services/accredited-programs','action':'Check accreditation where applicable.'},
    {'topic':'nursing','name':'NCSBN nursing regulatory resources','url':'https://www.ncsbn.org/','action':'Confirm state board approval and licensure requirements in the intended state.'},
    {'topic':'nursing','name':'HRSA Nurse Corps Scholarship','url':'https://bhw.hrsa.gov/programs/nurse-corps/scholarship','action':'Check current eligibility, application cycle and service obligation before considering the program.'},
    {'topic':'program','name':'NCES College Navigator','url':'https://nces.ed.gov/collegenavigator/','action':'Verify institution details and contact admissions for current requirements and deadlines.'},
    {'topic':'program','name':'NCES CIP taxonomy','url':'https://nces.ed.gov/ipeds/cipcode/Default.aspx?y=56','action':'Look up exact instructional program definitions.'},
]
@app.get('/api/advisor/resources')
def advisor_resources(topic:Literal['all','funding','transfer','nursing','program']='all'):
    return {'method':'curated evidence retrieval and checklist, not generative AI','results':[r for r in RESOURCE_GUIDE if topic=='all' or r['topic']==topic],'warning':'Verify official sources. No eligibility, transfer-credit, funding or admission decision is made.'}

from grounded_advisor import retrieve, extractive, generate, generation_available, authorize_generation, reserve_call, WARNING
from import_scorecard import STATES
from fastapi import Header

class AdvisorQuestion(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    question: str=Field(min_length=3,max_length=500)
    subject: str=Field(default='',max_length=100)
    state: str=Field(default='',max_length=2)
    credential: str=Field(default='',max_length=2)
    budget: float|None=Field(default=None,ge=0,le=1000000)
    residency: Literal['in','out']='in'
    anchor_id: str=Field(default='',pattern=r'^\d{0,12}$')
    generate: bool=False

@app.get('/api/advisor/status')
def grounded_status():
    return {'retrieval_ready':CATALOG is not None and PROGRAM_INDEX is not None,'similarity_ready':REAL_MODEL is not None,'generation_enabled':generation_available(),'default_mode':'evidence_retrieval','privacy':'Do not enter identifying or sensitive information. Optional generation sends question and selected public evidence to the configured model provider.'}

@app.post('/api/advisor/ask')
def grounded_ask(p:AdvisorQuestion,x_advisor_token:str=Header(default='',max_length=256)):
    p=p.model_copy(update={'state':p.state.upper()})
    if not p.question.strip() or (p.state and p.state not in STATES) or (p.credential and p.credential not in AWARDS):
        raise HTTPException(422,'Invalid question, state or credential')
    if p.generate and not authorize_generation(x_advisor_token):
        raise HTTPException(403,'Optional generation is disabled or access token is invalid.')
    evidence,notes=retrieve(p,CATALOG,PROGRAM_INDEX,REAL_MODEL,RESOURCE_GUIDE)
    answer=extractive(evidence,notes)
    if p.generate and evidence:
        if not reserve_call():raise HTTPException(429,'Generation quota reached; use evidence retrieval instead.')
        try:
            answer['claims']=generate(p.question,evidence,notes)
            answer['mode']='llm_rag'
        except Exception:
            log.warning('Optional advisor generation unavailable; returned original evidence instead.')
            answer['mode']='evidence_retrieval_fallback'
    return {**answer,'evidence':evidence,'warning':WARNING,'human_review_required':True}

from governance import quality_snapshot
from functools import lru_cache

@lru_cache(maxsize=1)
def _quality_for_release(catalog_identity,model_identity,index_identity):
    return quality_snapshot(CATALOG,REAL_MODEL,PROGRAM_INDEX)

@app.get('/api/governance/quality')
def governance_quality():
    return {'application_version':app.version,**_quality_for_release(id(CATALOG),id(REAL_MODEL),id(PROGRAM_INDEX))}

@app.get('/workspace.js',include_in_schema=False)
def workspace_script():
    return FileResponse(ROOT/'workspace.js',media_type='application/javascript')

@app.get('/design.css',include_in_schema=False)
def design_styles():
    return FileResponse(ROOT/'design.css',media_type='text/css')

from program_intelligence import select_codes

@app.get('/api/national/compare')
def compare_national(ids: str=Query(...,max_length=60),subject:str=Query('',max_length=100),
                     credential:str=Query('',max_length=2),budget:float|None=Query(None,ge=0,le=1000000),
                     residency:Literal['in','out']='in'):
    import re
    keys=ids.split(',')
    if not 1<=len(keys)<=4 or len(set(keys))!=len(keys) or not all(re.fullmatch(r'\d{1,12}',k) for k in keys):
        raise HTTPException(422,'Choose one to four distinct federal institution identifiers.')
    if credential and credential not in AWARDS:
        raise HTTPException(422,'Invalid credential.')
    if not CATALOG:raise HTTPException(503,'National catalog unavailable.')
    schools={s['id']:s for s in CATALOG['institutions']}
    if any(k not in schools for k in keys):raise HTTPException(404,'An institution is not in the current catalog.')
    selected={k:[] for k in keys}
    if PROGRAM_INDEX and subject.strip():
        for cip in select_codes(PROGRAM_INDEX,subject):
            for uid,lev,n in PROGRAM_INDEX['groups'][cip]:
                if uid in selected and (not credential or credential==lev):
                    selected[uid].append({'cip':cip,'credential':lev,'label':AWARDS[lev],'awards':n})
    rows=[]
    for k in keys:
        s=schools[k];cost=s.get('tuition_in' if residency=='in' else 'tuition_out')
        status='not_requested' if budget is None else 'unknown' if cost is None else 'verify_zero' if cost==0 else 'within_historical_budget' if cost<=budget else 'above_before_aid'
        matches=selected[k]
        rows.append({**s,'outcomes':outcome_values(k),'budget_status':status,'model_eligible':raw_features(s) is not None,
          'program_match_count':len(matches) if PROGRAM_INDEX and subject.strip() else None,
          'program_matches':matches[:10],'matching_awards':sum(m['awards'] for m in matches) if PROGRAM_INDEX and subject.strip() else None})
    return {'results':rows,'provider':CATALOG.get('provider'),'tuition_year':CATALOG.get('tuition_year'),
            'program_release':PROGRAM_INDEX['release'] if PROGRAM_INDEX else None,'outcome_fields':OUTCOMES['fields'] if OUTCOMES else {},'subject':subject.strip(),
            'budget':budget,'residency':residency,'net_price_directory':'https://collegecost.ed.gov/net-price',
            'warning':'Historical institution tuition, not total cost or personal net price. Award records are not current program availability, accreditation or licensure. No quality or admission ranking.'}

from advisor_chat import resolve
class ChatPreferences(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    subject:str=Field(default='',max_length=100)
    state:str=Field(default='',max_length=2)
    credential:str=Field(default='',max_length=2)
    budget:float|None=Field(default=None,ge=0,le=1000000)
    residency:Literal['in','out']|None=None
    anchor_id:str=Field(default='',pattern=r'^\d{0,12}$')
class ChatQuestion(ChatPreferences):
    question:str=Field(min_length=3,max_length=500)
    previous:ChatPreferences|None=None
    generate:bool=False

@app.post('/api/advisor/chat')
def academic_chat(p:ChatQuestion,x_advisor_token:str=Header(default='',max_length=256)):
    if not p.question.strip():raise HTTPException(422,'Enter a question.')
    if p.generate and not authorize_generation(x_advisor_token):raise HTTPException(403,'Optional generation is disabled or access token is invalid.')
    explicit=p.model_dump(exclude={'question','previous','generate'},exclude_none=True)
    if explicit.get('state'):explicit['state']=explicit['state'].upper()
    previous=p.previous.model_dump(exclude_none=True) if p.previous else None
    if previous and previous.get('state'):previous['state']=previous['state'].upper()
    prefs,notes,detected=resolve(p.question,explicit,previous)
    if prefs['state'] and prefs['state'] not in STATES or prefs['credential'] and prefs['credential'] not in AWARDS:
        raise HTTPException(422,'Invalid state or credential.')
    if any('Multiple ' in x for x in notes) and any(k in detected and not detected[k] and not explicit.get(k) for k in ('state','subject','credential')):
        answer=extractive([],notes)
        answer.update(evidence=[],warning=WARNING,human_review_required=True)
    else:
        answer=grounded_ask(AdvisorQuestion(question=p.question,generate=p.generate,**prefs),x_advisor_token)
        if notes:answer['answer']=' '.join(notes)+' '+answer['answer']
    return {**answer,'resolved_preferences':prefs,'detected_preferences':detected,'context_reused':bool(previous),'interpretation':'Deterministic interpretation of common subjects, US states, credentials and explicit budget phrases; advanced filters take precedence. Review the interpreted preferences.'}


from fastapi.responses import JSONResponse
import re

@app.get('/api/account/config')
def account_config():
    url=os.getenv('ICAPP_SUPABASE_URL','').rstrip('/')
    key=os.getenv('ICAPP_SUPABASE_PUBLISHABLE_KEY','')
    mode=os.getenv('ICAPP_AUTH_MODE','email_password_pilot')
    enabled=mode in ('email_password_pilot','email_otp_pilot') and os.getenv('ICAPP_AUTH_PILOT')=='1' and url=='https://oxgcgfhxpdkqxmvhayeq.supabase.co' and bool(re.fullmatch(r'sb_publishable_[A-Za-z0-9_-]+',key))
    return JSONResponse({'enabled':enabled,**({'url':url,'key':key} if enabled else {}),'mode':mode if enabled else 'guest_only'},headers={'Cache-Control':'no-store'})

@app.get('/account.js',include_in_schema=False)
def account_script():
    return FileResponse(ROOT/'account.js',media_type='application/javascript')


# Independent federal outcomes dataset; no account access or model mutation.
OUTCOMES=None
try:
    candidate=json.loads((ROOT/'outcomes.json').read_text(encoding='utf-8'))
    if candidate['schema']==1 and candidate['provider']=='NCES IPEDS' and isinstance(candidate['records'],dict):
        OUTCOMES=candidate
except (OSError,ValueError,KeyError,TypeError):
    log.info('Federal financial outcomes not available')

def outcome_values(uid):
    return OUTCOMES['records'].get(uid,{k:None for k in OUTCOMES['fields']}) if OUTCOMES else {}

@app.get('/api/outcomes/status')
def outcome_status():
    return {'ready':OUTCOMES is not None,'provider':'NCES IPEDS','coverage':OUTCOMES['coverage'] if OUTCOMES else {},
            'fields':OUTCOMES['fields'] if OUTCOMES else {},'sources':OUTCOMES['sources'] if OUTCOMES else {},
            'institution_count':len(OUTCOMES['records']) if OUTCOMES else 0,
            'catalog_count':len(CATALOG['institutions']) if CATALOG else 0,
            'debt_earnings':'Not available in this release; no estimates substituted.'}

@app.get('/api/outcomes/search')
def outcome_search(q:str=Query('',max_length=100),state:str=Query('',max_length=2),page:int=Query(1,ge=1,le=10000)):
    if not OUTCOMES or not CATALOG:raise HTTPException(503,'Federal outcome data not available.')
    state=state.upper()
    if state and state not in STATES:raise HTTPException(422,'Invalid state.')
    q=q.strip().casefold()
    matches=[s for s in CATALOG['institutions'] if (not state or s['state']==state) and (not q or q in s['name'].casefold() or q==s['id'])]
    matches.sort(key=lambda s:(s['name'].casefold(),s['id']))
    return {'total':len(matches),'page':page,'limit':25,'fields':OUTCOMES['fields'],
      'results':[{'id':s['id'],'name':s['name'],'state':s['state'],'city':s['city'],'level':s['level'],'source':s['source'],'tuition_in':s['tuition_in'],'tuition_out':s['tuition_out'],'outcomes':outcome_values(s['id'])} for s in matches[(page-1)*25:page*25]],
      'warning':'Historical institutional cohorts, not personal cost, aid eligibility, program graduation rates or predicted outcomes. Compare similar institution types and reporting periods.'}


# Career data are separate public, non-personal evidence. No changes to model or cloud schema.
CAREERS=None
try:
    candidate=json.loads((ROOT/'careers.json').read_text(encoding='utf-8'))
    if candidate['schema']==1 and candidate['wage_year']==2025 and candidate['projection_period']=='2025–35' and isinstance(candidate['records'],list):
        CAREERS=candidate
except (OSError,ValueError,KeyError,TypeError):
    log.info('Career evidence not available')
CAREER_BY_SOC={r['soc']:r for r in CAREERS['records']} if CAREERS else {}
CAREER_WARNING='National occupation medians are not graduate or starting salaries. Projections are not guarantees. Linked academic fields are exploratory; historical awards do not establish current availability, professional licensure or eligibility.'

@app.get('/api/careers/status')
def career_status():
    return {'ready':CAREERS is not None,'occupation_count':len(CAREER_BY_SOC),
            'mapped_count':sum(bool(r['cips']) for r in CAREER_BY_SOC.values()),
            'wage_year':CAREERS['wage_year'] if CAREERS else None,
            'projection_period':CAREERS['projection_period'] if CAREERS else None,
            'sources':CAREERS['sources'] if CAREERS else {},'warning':CAREER_WARNING}

@app.get('/api/careers/search')
def career_search(q:str=Query('',max_length=100),page:int=Query(1,ge=1,le=10000)):
    if not CAREERS:raise HTTPException(503,'Career evidence unavailable.')
    q=q.strip().casefold()
    terms=q.split()
    matches=[r for r in CAREER_BY_SOC.values() if not q or q==r['soc'] or all(t in (r['title']+' '+r['aliases']).casefold() for t in terms)]
    matches.sort(key=lambda r:(0 if q==r['soc'] or q==r['title'].casefold() else 1,r['title'].casefold(),r['soc']))
    return {'total':len(matches),'page':page,'limit':20,'results':matches[(page-1)*20:page*20],
            'wage_year':CAREERS['wage_year'],'projection_period':CAREERS['projection_period'],'warning':CAREER_WARNING}

@app.get('/api/careers/{soc}/programs')
def career_programs(soc:str,state:str=Query('',max_length=2),credential:str=Query('',max_length=2),page:int=Query(1,ge=1,le=10000)):
    if not CAREERS or not PROGRAM_INDEX or not CATALOG:raise HTTPException(503,'Career or academic evidence unavailable.')
    career=CAREER_BY_SOC.get(soc)
    if career is None:raise HTTPException(404,'Occupation not in current snapshot.')
    state=state.upper()
    if (state and state not in STATES) or (credential and credential not in AWARDS):raise HTTPException(422,'Invalid state or credential.')
    schools={s['id']:s for s in CATALOG['institutions']}
    records=[]
    for cip in career['cips']:
        for uid,lev,n in PROGRAM_INDEX['groups'].get(cip,[]):
            s=schools.get(uid)
            if not s or (state and s['state']!=state) or (credential and lev!=credential):continue
            records.append({'id':uid,'name':s['name'],'city':s['city'],'state':s['state'],'cip':cip,'credential':lev,
              'credential_label':AWARDS[lev],'awards':n,'source':s['source'],'tuition_in':s['tuition_in'],'tuition_out':s['tuition_out']})
    records.sort(key=lambda r:(r['name'].casefold(),r['cip'],r['credential']))
    return {'occupation':career['title'],'mapping':career['mapping'],'cips':career['cips'],'total':len(records),
            'institution_count':len({r['id'] for r in records}),'page':page,'limit':25,'results':records[(page-1)*25:page*25],
            'release':PROGRAM_INDEX['release'],'warning':CAREER_WARNING}


from nursing_exam_policies import LABELS as EXIT_EXAM_LABELS
from nursing_navigator import ROUTES, WARNING as NURSING_WARNING, resources as nursing_resources, matching_records
@app.get('/api/nursing/routes')
def nursing_routes():
    return {'ready':PROGRAM_INDEX is not None and CATALOG is not None,'exit_exam_categories':EXIT_EXAM_LABELS,'routes':[{'id':k,**v,'career':CAREER_BY_SOC.get(v['soc']) if v['soc'] else None} for k,v in ROUTES.items()],'warning':NURSING_WARNING}

@app.get('/api/nursing/resources')
def nursing_resource_api(state:str=Query('',max_length=2)):
    state=state.upper()
    if state and state not in STATES:raise HTTPException(422,'Invalid state.')
    return nursing_resources(state)

@app.get('/api/nursing/search')
def nursing_search(route:str=Query(...,max_length=20),state:str=Query('',max_length=2),q:str=Query('',max_length=100),exit_status:str=Query('',max_length=40),page:int=Query(1,ge=1,le=10000)):
    if not PROGRAM_INDEX or not CATALOG:raise HTTPException(503,'Historical program evidence unavailable.')
    state=state.upper()
    if route not in ROUTES or (state and state not in STATES):raise HTTPException(422,'Invalid route or state.')
    if exit_status and exit_status not in EXIT_EXAM_LABELS:raise HTTPException(422,'Invalid exit exam category.')
    records=matching_records(route,PROGRAM_INDEX,CATALOG,state,q.strip(),exit_status)
    return {'route':ROUTES[route]['label'],'description':ROUTES[route]['description'],'total':len(records),'institution_count':len({r['id'] for r in records}),'reported_awards':sum(r['awards'] for r in records),'release':PROGRAM_INDEX['release'],'page':page,'limit':25,'results':records[(page-1)*25:page*25],'warning':NURSING_WARNING,'practice_state_note':'The institution state filter is not the intended practice jurisdiction.'}


from scholarship_intelligence import router as scholarship_router
app.include_router(scholarship_router)

from transfer_intelligence import router as transfer_router
app.include_router(transfer_router)

from application_companion import router as companion_router
app.include_router(companion_router)


from integrated_journey import router as integrated_router, module_summary
from scholarship_intelligence import scholarship_status
from transfer_intelligence import status as transfer_status
from application_companion import status as companion_status
app.include_router(integrated_router)

@app.get('/api/integrated/status', tags=['Integrated MVP'])
def integrated_status():
    n=national_status()
    p=program_status()
    f=outcome_status()
    c=career_status()
    nurse=nursing_routes()
    sc=scholarship_status()
    tr=transfer_status()
    cp=companion_status()
    return {'version':app.version, **module_summary([
        ('colleges','College discovery',n['ready'],n['count'],'institutions'),
        ('programs','Academic programs',p['ready'] and n['ready'],p['records'],'historical award records'),
        ('ml','Institutional machine learning',REAL_MODEL is not None and CATALOG is not None,None,'descriptive model'),
        ('outcomes','Financial outcomes',f['ready'] and n['ready'],f['institution_count'],'institutions'),
        ('careers','Career pathways',c['ready'],c['occupation_count'],'occupations'),
        ('nursing','Nursing navigator',nurse['ready'],len(nurse['routes']),'routes'),
        ('scholarships','Scholarship intelligence',sc['ready'],sc['count'],'funding records'),
        ('transfer','Transfer intelligence',tr['ready'],tr['count'],'pathway listings'),
        ('companion','Application companion',cp['ready'],len(cp['routes']),'applicant routes'),
    ])}
