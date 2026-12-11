"""Import authoritative federal outcome data separately from model and account state."""
import json, os, tempfile, math
from pathlib import Path
from import_scorecard import ROOT, IPEDS_BASE, ipeds_rows, rows, download, digest, code
SFA=IPEDS_BASE+'SFA2223.zip'
GR=IPEDS_BASE+'DRVGR2024.zip'
# Verify the current-year field names and definitions against the publisher dictionary.
FIELDS={
 'net_price': {'label':'Average net price','unit':'USD','period':'2022-23','source':'SFA2223','cohort':'Full-time first-time degree/certificate-seeking undergraduates receiving grant or scholarship aid; public institutions use lower resident tuition; program reporters may use program-period costs.'},
 'pell_pct': {'label':'Pell Grant recipients','unit':'percent','period':'2022-23','source':'SFA2223','cohort':'Full-time first-time degree/certificate-seeking undergraduate cohort.'},
 'loan_pct': {'label':'Federal student loan recipients','unit':'percent','period':'2022-23','source':'SFA2223','cohort':'Full-time first-time degree/certificate-seeking undergraduate cohort.'},
 'graduation_pct': {'label':'Graduation within 150% of normal time','unit':'percent','period':'2024 reporting year','source':'DRVGR2024','cohort':'Adjusted full-time first-time degree/certificate-seeking cohort; 2018 entry at four-year institutions, 2021 at less-than-four-year institutions.'}
}
def numeric(v, percentage=False, signed=False):
    try:
        x=float(v)
        if not math.isfinite(x) or x in (-1,-2,-3,-4,-5,-6,-7,-8,-9) or (not signed and x<0) or (percentage and x>100):return None
        return int(x) if x.is_integer() else x
    except (ValueError,TypeError):return None
def build(catalog,sfa,gr):
    schools={s['id']:s for s in catalog['institutions']}
    ids=set(schools)
    result={}
    for r in ipeds_rows(sfa,{'UNITID','NPIST2','NPGRN2','PGRNT_P','FLOAN_P'}):
        uid=code(r['UNITID'])
        if uid not in ids:continue
        if uid in result:raise ValueError('Duplicate SFA institution '+uid)
        # Preserve negative/missing sentinel values as unknown rather than free attendance.
        result[uid]={'net_price':numeric(r['NPIST2'] if schools[uid]['ownership']=='1' else r['NPGRN2']),'pell_pct':numeric(r['PGRNT_P'],True),'loan_pct':numeric(r['FLOAN_P'],True),'graduation_pct':None}
    seen=set()
    for r in ipeds_rows(gr,{'UNITID','GRRTTOT'}):
        uid=code(r['UNITID'])
        if uid not in ids:continue
        if uid in seen:raise ValueError('Duplicate graduation institution '+uid)
        seen.add(uid)
        result.setdefault(uid,{k:None for k in FIELDS})['graduation_pct']=numeric(r['GRRTTOT'],True)
    coverage={k:sum(v[k] is not None for v in result.values()) for k in FIELDS}
    if any(v<1000 for v in coverage.values()):raise ValueError('Unexpectedly low metric coverage: '+str(coverage))
    return {'schema':1,'provider':'NCES IPEDS','fields':FIELDS,'sources':{'SFA2223':{'url':SFA,'sha256':digest(sfa)},FIELDS['graduation_pct']['source']:{'url':IPEDS_BASE+FIELDS['graduation_pct']['source']+'.zip','sha256':digest(gr)}},'coverage':coverage,'records':result}
def main():
    catalog=json.loads((ROOT/'scorecard_catalog.json').read_text())
    with tempfile.TemporaryDirectory() as d:
        a,b=Path(d)/'sfa.zip',Path(d)/'gr.zip'
        print('Downloading',SFA,flush=True);download(SFA,a)
        print('Downloading',GR,flush=True)
        try:download(GR,b)
        except Exception as exc:
            print('2024 graduation source unavailable:',exc,flush=True)
            global_gr=IPEDS_BASE+'DRVGR2023.zip'
            download(global_gr,b)
            FIELDS['graduation_pct'].update(period='2023 reporting year',source='DRVGR2023',cohort='Adjusted full-time first-time degree/certificate-seeking cohort; 2017 entry at four-year institutions, 2020 at less-than-four-year institutions.')
        data=build(catalog,a,b)
        out=ROOT/'outcomes.json';tmp=out.with_suffix('.tmp')
        tmp.write_text(json.dumps(data,separators=(',',':')),encoding='utf-8');os.replace(tmp,out)
        print('Outcome coverage:',json.dumps(data['coverage']), 'institution records:',len(data['records']),flush=True)
if __name__=='__main__':main()
