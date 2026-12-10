"""Real institutional feature transform, fingerprint and lightweight inference.
No training dependencies are needed on Render.
"""
import hashlib, math, json

LEVELS = ('1','2','3')
OWNERS = ('1','2','3')
FEATURES = ['log1p_in_state_tuition','log1p_out_of_state_tuition'] + ['level_'+x for x in LEVELS] + ['ownership_'+x for x in OWNERS]

def fingerprint(catalog):
    return hashlib.sha256(json.dumps(catalog,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()

def raw_features(s):
    a,b=s.get('tuition_in'),s.get('tuition_out')
    level,owner=s.get('level'),s.get('ownership')
    if a is None or b is None or level not in LEVELS or owner not in OWNERS: return None
    if not all(isinstance(x,(int,float)) and math.isfinite(x) and x>=0 for x in (a,b)): return None
    return [math.log1p(a),math.log1p(b)]+[float(level==x) for x in LEVELS]+[float(owner==x) for x in OWNERS]

def vector(s,model):
    x=raw_features(s)
    if x is None: return None
    return [(x[i]-model['mean'][i])/model['scale'][i] if i<2 else x[i] for i in range(len(x))]

def distance2(a,b):
    return sum((x-y)**2 for x,y in zip(a,b))

def segment(v,model):
    return min(range(len(model['centers'])),key=lambda i:distance2(v,model['centers'][i]))

def matches_category(s,category):
    return category=='all' or (category=='associate' and s.get('level')=='2') or (category=='bachelor' and s.get('level')=='1') or (category=='nursing' and bool(s.get('nursing')))

def similar(catalog,model,anchor_id,category='all',state='',limit=10,same_level=True):
    schools=catalog['institutions']
    anchor=next((s for s in schools if s['id']==anchor_id),None)
    if anchor is None: raise KeyError(anchor_id)
    base=vector(anchor,model)
    if base is None: raise ValueError('Anchor lacks comparable tuition or sector information. Select another institution.')
    candidates=[]
    for s in schools:
        if s['id']==anchor_id or (state and s['state']!=state) or not matches_category(s,category): continue
        if same_level and s.get('level')!=anchor.get('level'): continue
        v=vector(s,model)
        if v is None: continue
        d=math.sqrt(distance2(base,v))
        candidates.append(dict(id=s['id'],name=s['name'],city=s['city'],state=s['state'],level=s['level'],ownership=s['ownership'],tuition_in=s['tuition_in'],tuition_out=s['tuition_out'],nursing=s['nursing'],source=s['source'],cluster=segment(v,model)+1,distance=round(d,5),
            in_state_difference=s['tuition_in']-anchor['tuition_in'],out_of_state_difference=s['tuition_out']-anchor['tuition_out'],same_ownership=s['ownership']==anchor['ownership']))
    candidates.sort(key=lambda s:(s['distance'],s['id']))
    return {'anchor':{**anchor,'cluster':segment(base,model)+1},'results':candidates[:limit],'eligible_candidates':len(candidates),'method':'Exact nearest neighbors in transformed tuition and institutional sector feature space','warning':'Similarity is not educational quality, admission likelihood, accreditation or individual affordability. Historical tuition excludes fees and aid; verify current details.'}
