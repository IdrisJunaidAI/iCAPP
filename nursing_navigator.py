"""Nursing education evidence and regulatory verification. Not a licensure engine."""
from program_intelligence import AWARDS
from nursing_exam_policies import exam_policy
REVIEWED='2026-12-10'
RESOURCES=[
 {'title':'NCSBN state nursing boards','url':'https://www.ncsbn.org/membership/member-boards.page','purpose':'Find the regulator for your intended practice jurisdiction.'},
 {'title':'NCSBN licensure requirements','url':'https://www.ncsbn.org/nursing-regulation/education/board-of-nursing-licensure-requirements.page','purpose':'Check state-specific education and distance-learning requirements.'},
 {'title':'NCLEX registration','url':'https://www.nclex.com/register','purpose':'The regulatory body determines exam eligibility; register for the appropriate exam separately.'},
 {'title':'ACEN program directory','url':'https://www.acenursing.org/search-programs','purpose':'Verify programmatic accreditation for the specific credential and campus.'},
 {'title':'CCNE accredited programs','url':'https://www.aacnnursing.org/ccne-accreditation/find-accredited-programs','purpose':'Verify applicable collegiate nursing program accreditation.'}]
TX=[
 {'title':'Texas BON approved education programs and NCLEX pass rates','url':'https://www.bon.texas.gov/education_programs.asp.html','purpose':'Verify the exact prelicensure program, current approval and published pass-rate cohorts.'},
 {'title':'Texas BON licensure by examination','url':'https://www.bon.texas.gov/licensure_examination.asp.html','purpose':'Review RN/LVN examination, jurisprudence and other current requirements.'},
 {'title':'Texas BON endorsement','url':'https://bon.texas.gov/applications_endorsement.asp.html','purpose':'Already licensed elsewhere? Review the endorsement process.'}]
ROUTES={
 'assistant':{'label':'Nursing assistant training','cip':['513902'],'awards':['20','21','2','3','4'],'description':'Explore nurse aide education evidence. Nurse aide certification and registry requirements differ from RN/LVN licensure. Check the state nurse aide authority; many training programs are outside IPEDS.','soc':'31-1131'},
 'practical':{'label':'Practical or vocational nursing','cip':['513901'],'awards':['20','21','2','3','4'],'description':'Explore vocational/practical nursing awards. Verify a current board-approved prelicensure program and NCLEX-PN eligibility before enrolling.','soc':'29-2061'},
 'adn':{'label':'Associate degree registered nursing','cip':['513801'],'awards':['3'],'description':'Explore associate registered nursing awards. Confirm that the specific program is approved for initial RN licensure; award data do not identify bridge versus initial-entry programs.','soc':'29-1141'},
 'bsn':{'label':'Bachelor degree registered nursing','cip':['513801'],'awards':['5'],'description':'Explore bachelor registered nursing awards. IPEDS cannot distinguish initial-entry BSN, accelerated BSN or RN-to-BSN. Ask the institution which routes are currently offered.','soc':'29-1141'},
 'bridge':{'label':'Licensed nurse degree progression','cip':['513801'],'awards':['3','5'],'description':'Explore possible related associate and bachelor awards. LVN-to-RN and RN-to-BSN availability, prior-license requirements, credit transfer and clinical placement are unverified.','soc':'29-1141'},
 'graduate':{'label':'Graduate nursing exploration','cip_prefix':'5138','awards':['6','7','8','17','18','19'],'description':'Explore graduate nursing fields, including nonclinical fields. These awards do not prove APRN qualification, specialty certification, current admission requirements or licensure. Verify the exact role and credential with the regulator.','soc':None}}
WARNING='Historical first-major award records only. Current program availability, board approval, accreditation, bridge format, NCLEX pass rate and individual eligibility are not verified. Consult the institution and appropriate regulator before enrollment.'
CHECKS=[
 {'id':'program','label':'Confirm current program, campus, credential and entry route with the school.'},
 {'id':'board','label':'Confirm regulatory approval and education requirements in the intended practice state.'},
 {'id':'accreditation','label':'Check applicable programmatic accreditation independently of board approval.'},
 {'id':'exam','label':'Check the school exit exam, passing threshold, remediation, retakes and graduation/NCLEX clearance rules separately from licensing exams; confirm the current NCLEX pass-rate cohort.'},
 {'id':'cost','label':'Confirm prerequisites, clinical placement, total program cost and current financial aid.'}]
def resources(state):
    return {'reviewed':REVIEWED,'resources':(TX if state=='TX' else [])+RESOURCES,'checklist':CHECKS,'warning':WARNING,'state':state,'state_specific':state=='TX'}
def matching_records(route,index,catalog,state='',q='',exit_status=''):
    spec=ROUTES[route]; schools={s['id']:s for s in catalog['institutions']}
    codes=spec.get('cip') or [c for c in index['groups'] if c.startswith(spec['cip_prefix'])]
    records=[]
    for cip in codes:
        for uid,lev,n in index['groups'].get(cip,[]):
            s=schools.get(uid)
            if not s or lev not in spec['awards'] or (state and s['state']!=state) or (q and q.casefold() not in (s['name']+' '+s['city']).casefold() and q!=uid):continue
            policy=exam_policy(uid,cip,lev)
            if exit_status and policy['status']!=exit_status:continue
            records.append({'exit_exam':policy,'id':uid,'name':s['name'],'city':s['city'],'state':s['state'],'cip':cip,'credential':lev,'credential_label':AWARDS[lev],'awards':n,'source':s['source'],'tuition_in':s['tuition_in'],'approval_status':'unverified','accreditation_status':'unverified','eligibility_status':'not_assessed','bridge_status':'not_identified'})
    return sorted(records,key=lambda r:(r['name'].casefold(),r['cip'],r['credential']))
