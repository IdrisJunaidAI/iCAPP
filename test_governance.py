import unittest
from fastapi.testclient import TestClient
from main import app,CATALOG,REAL_MODEL,PROGRAM_INDEX
from governance import quality_snapshot
class GovernanceTests(unittest.TestCase):
    def test_release_quality(self):
        d=TestClient(app).get('/api/governance/quality').json()
        self.assertEqual(d['application_version'],'2.8.0')
        self.assertEqual(d['catalog_count'],len(CATALOG['institutions']))
        self.assertEqual(d['model_eligible'],REAL_MODEL['complete_count'])
        self.assertEqual(d['missing_tuition'],sum(x['tuition_in'] is None or x['tuition_out'] is None for x in CATALOG['institutions']))
        self.assertEqual(d['zero_tuition'],sum(x['tuition_in']==0 or x['tuition_out']==0 for x in CATALOG['institutions']))
        checks={x['id']:x['status'] for x in d['checks']}
        self.assertEqual(checks['DQ-01'],'pass')
        self.assertEqual(checks['DQ-02'],'pass')
        self.assertEqual(checks['ML-01'],'pass')
        self.assertEqual(checks['PR-01'],'pass')
    def test_missing_artifacts_fail_visible(self):
        d=quality_snapshot(None,None,None)
        self.assertEqual(d['catalog_count'],0)
        self.assertTrue(all(x['status']=='attention' for x in d['checks']))
    def test_mismatch(self):
        d=quality_snapshot(CATALOG,{**REAL_MODEL,'catalog_sha256':'invalid'},{**PROGRAM_INDEX,'archive_sha256':'invalid'})
        self.assertIsNone(d['model_metrics'])
        self.assertIsNone(d['program_records'])
        checks={x['id']:x['status'] for x in d['checks']}
        self.assertEqual(checks['ML-01'],'attention')
        self.assertEqual(checks['PR-01'],'attention')
    def test_workspace_script(self):
        r=TestClient(app).get('/workspace.js')
        self.assertEqual(r.status_code,200)
        self.assertIn('ICAPPWorkspace',r.text)
    def test_compare_program_evidence(self):
        c=TestClient(app)
        ids=[s['id'] for s in CATALOG['institutions'] if s['state']=='TX' and s['nursing']][:2]
        p=c.get('/api/national/compare',params={'ids':','.join(ids),'subject':'registered nursing','credential':'3','budget':5000}).json()
        self.assertEqual([s['id'] for s in p['results']],ids)
        for s in p['results']:
            self.assertTrue(all(x['cip']=='513801' and x['credential']=='3' for x in s['program_matches']))
            self.assertIn('budget_status',s)
            self.assertIn('source',s)
    def test_compare_validation(self):
        c=TestClient(app)
        for ids in ('1,1','1,2,3,4,5','bad'):
            self.assertEqual(c.get('/api/national/compare',params={'ids':ids}).status_code,422)
        self.assertEqual(c.get('/api/national/compare',params={'ids':'999999999999'}).status_code,404)
    def test_compare_missing_and_zero(self):
        c=TestClient(app)
        missing=next(s for s in CATALOG['institutions'] if s['tuition_in'] is None)
        zero=next(s for s in CATALOG['institutions'] if s['tuition_in']==0)
        p=c.get('/api/national/compare',params={'ids':missing['id']+','+zero['id'],'budget':1000}).json()
        self.assertEqual([s['budget_status'] for s in p['results']],['unknown','verify_zero'])
    def test_auth_disabled_by_default(self):
        from unittest.mock import patch
        import os
        with patch.dict(os.environ,{'ICAPP_AUTH_PILOT':'0','ICAPP_SUPABASE_URL':'','ICAPP_SUPABASE_PUBLISHABLE_KEY':''}):
            r=TestClient(app).get('/api/account/config')
            self.assertEqual(r.json(),{'enabled':False,'mode':'guest_only'})
            self.assertEqual(r.headers['cache-control'],'no-store')
    def test_auth_rejects_privileged_key(self):
        from unittest.mock import patch
        import os
        with patch.dict(os.environ,{'ICAPP_AUTH_PILOT':'1','ICAPP_SUPABASE_URL':'https://oxgcgfhxpdkqxmvhayeq.supabase.co','ICAPP_SUPABASE_PUBLISHABLE_KEY':'sb_secret_test'}):
            self.assertFalse(TestClient(app).get('/api/account/config').json()['enabled'])
    def test_auth_pilot_config(self):
        from unittest.mock import patch
        import os
        with patch.dict(os.environ,{'ICAPP_AUTH_PILOT':'1','ICAPP_SUPABASE_URL':'https://oxgcgfhxpdkqxmvhayeq.supabase.co','ICAPP_SUPABASE_PUBLISHABLE_KEY':'sb_publishable_test'}):
            self.assertTrue(TestClient(app).get('/api/account/config').json()['enabled'])
        self.assertEqual(TestClient(app).get('/account.js').status_code,200)
    def test_federal_outcome_coverage(self):
        from main import OUTCOMES
        d=TestClient(app).get('/api/outcomes/status').json()
        self.assertTrue(d['ready'])
        self.assertEqual(d['institution_count'],len(OUTCOMES['records']))
        self.assertEqual(d['catalog_count'],len(CATALOG['institutions']))
        ids={s['id'] for s in CATALOG['institutions']}
        self.assertTrue(set(OUTCOMES['records'])<=ids)
        for k,f in d['fields'].items():
            vals=[row[k] for row in OUTCOMES['records'].values() if row[k] is not None]
            self.assertEqual(len(vals),d['coverage'][k])
            self.assertGreater(len(vals),1000)
            self.assertTrue(all(0<=v<=100 if f['unit']=='percent' else v>=0 for v in vals))
            digest=d['sources'][f['source']]['sha256']; self.assertEqual(len(digest),64); self.assertTrue(all(ch in '0123456789abcdef' for ch in digest))
    def test_outcome_search_and_compare(self):
        c=TestClient(app)
        d=c.get('/api/outcomes/search',params={'q':'225423','state':'TX'}).json()
        self.assertEqual(d['total'],1)
        s=d['results'][0]
        self.assertEqual(s['id'],'225423')
        self.assertIsNotNone(s['outcomes']['net_price'])
        comp=c.get('/api/national/compare',params={'ids':'225423'}).json()
        self.assertEqual(comp['results'][0]['outcomes'],s['outcomes'])
        self.assertEqual(c.get('/api/outcomes/search',params={'state':'XX'}).status_code,422)
    def test_missing_outcomes_are_not_zero(self):
        from main import OUTCOMES,outcome_values
        self.assertTrue(any(v['net_price'] is None for v in OUTCOMES['records'].values()))
        self.assertTrue(all(v is None for v in outcome_values('unknown').values()))
        from import_outcomes import numeric
        self.assertIsNone(numeric('PrivacySuppressed'))
        self.assertIsNone(numeric('-2'))
        self.assertIsNone(numeric('101',True))
        self.assertEqual(numeric('0',True),0)
    def test_career_evidence_and_crosswalk(self):
        from main import CAREERS,CAREER_BY_SOC,PROGRAM_INDEX
        c=TestClient(app)
        d=c.get('/api/careers/status').json()
        self.assertTrue(d['ready'])
        self.assertEqual(d['occupation_count'],len(CAREER_BY_SOC))
        self.assertEqual(d['wage_year'],2025)
        self.assertEqual(d['mapped_count'],sum(bool(r['cips']) for r in CAREER_BY_SOC.values()))
        self.assertTrue(all(set(r['cips'])<=set(PROGRAM_INDEX['groups']) for r in CAREER_BY_SOC.values()))
        rn=c.get('/api/careers/search',params={'q':'29-1141'}).json()['results'][0]
        self.assertEqual(rn['wage'],97550)
        self.assertEqual(rn['growth'],5.6)
        self.assertEqual(rn['openings'],180800)
        self.assertIn('513801',rn['cips'])
        self.assertIn('official',CAREERS['sources']['crosswalk']['mode'])
    def test_career_program_linkage(self):
        c=TestClient(app)
        p=c.get('/api/careers/29-1141/programs',params={'state':'TX','credential':'3'}).json()
        self.assertGreater(p['total'],0)
        self.assertTrue(all(r['state']=='TX' and r['credential']=='3' and r['cip'] in p['cips'] for r in p['results']))
        self.assertIn('licensure',p['warning'])
        self.assertEqual(c.get('/api/careers/00-0000/programs').status_code,404)
        self.assertEqual(c.get('/api/careers/29-1141/programs',params={'state':'XX'}).status_code,422)
        self.assertEqual(c.get('/api/careers/29-1141/programs',params={'credential':'99'}).status_code,422)
    def test_career_search_and_pagination(self):
        c=TestClient(app)
        self.assertGreater(c.get('/api/careers/search',params={'q':'software'}).json()['total'],0)
        self.assertEqual(c.get('/api/careers/search',params={'q':'impossibleoccupationzzzzz'}).json()['total'],0)
        self.assertEqual(c.get('/api/careers/search',params={'page':0}).status_code,422)
        self.assertEqual(c.get('/api/careers/search',params={'page':10000}).json()['results'],[])
    def test_nursing_route_boundaries(self):
        c=TestClient(app)
        routes=c.get('/api/nursing/routes').json()
        self.assertTrue(routes['ready'])
        self.assertEqual(len(routes['routes']),6)
        p=c.get('/api/nursing/search',params={'route':'adn','state':'TX'}).json()
        self.assertEqual(p['institution_count'],58)
        self.assertEqual(p['reported_awards'],6419)
        self.assertTrue(all(r['cip']=='513801' and r['credential']=='3' and r['state']=='TX' for r in p['results']))
        self.assertTrue(all(r['approval_status']=='unverified' and r['accreditation_status']=='unverified' and r['eligibility_status']=='not_assessed' for r in p['results']))
        for route,code in [('bsn','5'),('practical',None),('assistant',None)]:
            d=c.get('/api/nursing/search',params={'route':route}).json()
            self.assertGreater(d['total'],0)
            if code:self.assertTrue(all(r['credential']==code for r in d['results']))
        b=c.get('/api/nursing/search',params={'route':'bridge','state':'TX'}).json()
        self.assertTrue(all(r['bridge_status']=='not_identified' for r in b['results']))
        self.assertEqual(c.get('/api/nursing/search',params={'route':'bad'}).status_code,422)
        self.assertEqual(c.get('/api/nursing/search',params={'route':'adn','state':'XX'}).status_code,422)
    def test_nursing_regulatory_scope(self):
        c=TestClient(app)
        tx=c.get('/api/nursing/resources',params={'state':'TX'}).json()
        other=c.get('/api/nursing/resources',params={'state':'CA'}).json()
        self.assertTrue(tx['state_specific'])
        self.assertFalse(other['state_specific'])
        self.assertTrue(any('bon.texas.gov' in r['url'] for r in tx['resources']))
        self.assertFalse(any('bon.texas.gov' in r['url'] for r in other['resources']))
        self.assertEqual(len(tx['checklist']),5)
        self.assertEqual(c.get('/api/nursing/resources',params={'state':'XX'}).status_code,422)
    def test_nursing_pagination_and_query(self):
        c=TestClient(app)
        d=c.get('/api/nursing/search',params={'route':'adn','state':'TX','q':'225423'}).json()
        self.assertTrue(all(r['id']=='225423' for r in d['results']))
        self.assertEqual(c.get('/api/nursing/search',params={'route':'adn','page':10000}).json()['results'],[])
        self.assertEqual(c.get('/api/nursing/search',params={'route':'adn','page':0}).status_code,422)
    def test_nursing_exit_exam_evidence(self):
        c=TestClient(app)
        from nursing_exam_policies import POLICIES
        from main import PROGRAM_INDEX
        for uid,cip,credential in POLICIES:
            self.assertTrue(any(r[0]==uid and r[1]==credential for r in PROGRAM_INDEX['groups'][cip]))
        def lookup(route,uid):
            d=c.get('/api/nursing/search',params={'route':route,'q':uid}).json()
            self.assertTrue(d['results'])
            return d['results'][0]['exit_exam']
        self.assertEqual(lookup('adn','222992')['status'],'required_threshold_unknown')
        self.assertEqual(lookup('practical','228608')['status'],'course_graded')
        self.assertEqual(lookup('bsn','134079')['status'],'pass_required')
        self.assertEqual(lookup('adn','483814')['status'],'no_pass_gate')
        self.assertEqual(lookup('adn','225423')['status'],'unverified')
        self.assertEqual(lookup('bsn','222992')['status'],'unverified')
        p=c.get('/api/nursing/search',params={'route':'adn','exit_status':'no_pass_gate'}).json()
        self.assertTrue(p['results'])
        self.assertTrue(all(r['exit_exam']['status']=='no_pass_gate' and r['exit_exam']['source'] for r in p['results']))
        self.assertEqual(c.get('/api/nursing/search',params={'route':'adn','exit_status':'no_exam'}).json()['total'],0)
        self.assertEqual(c.get('/api/nursing/search',params={'route':'adn','exit_status':'invalid'}).status_code,422)
if __name__=='__main__':unittest.main()
