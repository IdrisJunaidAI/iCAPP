"""Deterministic, bounded interpretation of common US academic chat requests.
Not an LLM; ambiguous preferences are disclosed rather than silently guessed.
"""
import re
from program_intelligence import ALIASES, AWARDS
from import_scorecard import STATES
STATE_NAMES=dict(zip(
    'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split(),
    'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming'.split('|')))
def resolve(question, explicit, previous=None):
    q=question.strip(); low=q.lower(); notes=[]; found={}
    # Match longest state names first, so West Virginia does not also match Virginia.
    pattern=r'\b(?:'+'|'.join(re.escape(x) for x in sorted(STATE_NAMES.values(),key=len,reverse=True))+r')\b'
    inverse={v.lower():k for k,v in STATE_NAMES.items()}
    states={inverse[x.group().lower()] for x in re.finditer(pattern,q,re.I)}
    states.update(x for x in re.findall(r'\b(?:in|near|state of)\s+([A-Z]{2})\b',q) if x in STATES)
    if len(states)==1:found['state']=next(iter(states))
    elif len(states)>1:notes.append('Multiple states mentioned. Select one state in filters for a state-specific search.');found['state']=''
    aliases=sorted(ALIASES,key=len,reverse=True)
    cip=re.search(r'\bCIP\s+(\d{2}(?:\.\d{2,4}|\d{2,4})?)\b',q,re.I)
    if cip:found['subject']=cip.group(1)
    else:
        # Capture distinct subjects, suppress aliases nested inside longer matches.
        spans=[]
        for phrase in aliases:
            for m in re.finditer(r'\b'+re.escape(phrase)+r'\b',low):
                if not any(m.start()<b and a<m.end() for a,b,_ in spans):spans.append((m.start(),m.end(),phrase))
        subjects={x[2] for x in spans}
        if subjects and subjects<={'registered nursing','rn','nursing'}:subjects={'registered nursing'} if subjects&{'registered nursing','rn'} else subjects
        if subjects and subjects<={'practical nursing','lpn','lvn','nursing'}:subjects={'practical nursing'}
        if len(subjects)==1:found['subject']=next(iter(subjects))
        elif len(subjects)>1:notes.append('Multiple subjects detected. Choose a single subject or CIP code to search.');found['subject']=''
    credentials=set()
    for pat,code in [(r"\b(?:associate(?:'s|s)?|adn)\b",'3'),(r"\b(?:bachelor(?:'s|s)?|bsn)\b",'5'),(r"\b(?:master(?:'s|s)?|msn)\b",'7')]:
        if re.search(pat,low):credentials.add(code)
    if len(credentials)==1:found['credential']=next(iter(credentials))
    elif len(credentials)>1:notes.append('Multiple credentials mentioned; select one to narrow results.');found['credential']=''
    if re.search(r'\b(?:adn|bsn|msn)\b',low) and 'subject' not in found:found['subject']='registered nursing'
    if re.search(r'\b(?:accelerated|rn.to.bsn|online)\b',low):notes.append('Delivery format and exact accelerated or bridge pathways are not verified by historical awards.')
    budget=re.search(r'\b(?:under|below|within|up to|budget(?: of| is)?|less than|maximum)\s*\$?\s*(\d[\d,]*(?:\.\d{1,2})?)\s*(k\b)?',low)
    if budget and (not re.match(r'\s*(?:years?|months?|weeks?|credits?)\b',low[budget.end():]) or 'float(budget.group(1).replace(',',''))*(1000 if budget.group(2) else 1)
        if 0<=val<=1000000:found['budget']=val
        else:notes.append('Budget outside the supported range; enter a valid annual tuition budget.')
    if re.search(r'\bout[ -]of[ -]state\b|\bnonresident\b',low):found['residency']='out'
    elif re.search(r'\bin[ -]state\b',low):found['residency']='in'
    if re.search(r'\b(?:any state|nationwide|all states|anywhere)\b',low):found['state']=''
    if re.search(r'\b(?:any credential|any degree|all credentials)\b',low):found['credential']=''
    if re.search(r'\b(?:no budget|any budget|ignore budget)\b',low):found['budget']=None
    base={'subject':'','state':'','credential':'','budget':None,'residency':'in','anchor_id':''}
    if previous:base.update(previous)
    base.update(found)
    # Explicit advanced fields win over inference or context.
    base.update({k:v for k,v in explicit.items() if v is not None and v!=''})
    return base,notes,found
 in budget.group(0)):
        val=float(budget.group(1).replace(',',''))*(1000 if budget.group(2) else 1)
        if 0<=val<=1000000:found['budget']=val
        else:notes.append('Budget outside the supported range; enter a valid annual tuition budget.')
    if re.search(r'\bout[ -]of[ -]state\b|\bnonresident\b',low):found['residency']='out'
    elif re.search(r'\bin[ -]state\b',low):found['residency']='in'
    if re.search(r'\b(?:any state|nationwide|all states|anywhere)\b',low):found['state']=''
    if re.search(r'\b(?:any credential|any degree|all credentials)\b',low):found['credential']=''
    if re.search(r'\b(?:no budget|any budget|ignore budget)\b',low):found['budget']=None
    base={'subject':'','state':'','credential':'','budget':None,'residency':'in','anchor_id':''}
    if previous:base.update(previous)
    base.update(found)
    # Explicit advanced fields win over inference or context.
    base.update({k:v for k,v in explicit.items() if v is not None and v!=''})
    return base,notes,found
