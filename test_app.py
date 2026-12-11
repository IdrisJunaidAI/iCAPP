import unittest
from fastapi.testclient import TestClient
from main import app, DATA

class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.profile = dict(gpa=4, budget=100000, major='Computer Science', state='Texas', size=0, transfer=False)
    def test_home(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('iCAPP', response.text)
    def test_health(self):
        self.assertEqual(self.client.get('/health').json()['institutions'], 60)
    def test_model(self):
        self.assertAlmostEqual(self.client.get('/api/model').json()['silhouette'], .701)
    def test_ranking(self):
        rows = self.client.post('/api/recommend', json=self.profile).json()['results']
        self.assertEqual(len(rows), 60)
        self.assertTrue(all(0 <= x['score'] <= 100 for x in rows))
        self.assertEqual([x['id'] for x in rows], [x['id'] for x in sorted(rows, key=lambda x: (len(x['failures']), -x['score'], x['id']))])
        self.assertEqual({x['id']:x['cluster'] for x in rows}, {x['id']:x['cluster'] for x in DATA})
    def test_zero_budget(self):
        rows = self.client.post('/api/recommend', json={**self.profile, 'budget':0}).json()['results']
        self.assertTrue(all('Above tuition budget' in x['failures'] for x in rows))
    def test_invalid_gpa(self):
        self.assertEqual(self.client.post('/api/recommend', json={**self.profile, 'gpa':5}).status_code, 422)
    def test_program_constraint(self):
        rows = self.client.post('/api/recommend', json=self.profile).json()['results']
        self.assertTrue(all(('Program unavailable' in x['failures']) == ('Computer Science' not in x['major']) for x in rows))
    def test_transfer_constraint(self):
        rows = self.client.post('/api/recommend', json={**self.profile, 'transfer':True}).json()['results']
        self.assertTrue(all(('Transfer unavailable' in x['failures']) == (not x['transfer']) for x in rows))
    def test_real_directory(self):
        payload = self.client.get('/api/institutions').json()
        self.assertEqual(payload['data_mode'], 'official_source_directory')
        self.assertEqual(len(payload['results']), 5)
        self.assertTrue(all(x['url'].startswith('https://') and x['gpa'] is None and x['tuition'] is None for x in payload['results']))
    def test_real_directory_search(self):
        self.assertEqual(len(self.client.get('/api/institutions', params={'q':'Houston'}).json()['results']), 3)
        self.assertEqual(self.client.get('/api/institutions', params={'q':'nonexistent'}).json()['results'], [])
    def test_real_cost_comparison(self):
        r = self.client.post('/api/compare-costs', json={'budget':12000,'residency':'resident'})
        self.assertEqual(r.status_code, 200)
        rows = r.json()['results']
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]['minimum'], 2541)
        self.assertEqual(next(x for x in rows if 'Austin' in x['name'])['status'], 'range_overlaps_budget')
        self.assertEqual(next(x for x in rows if 'Rice' in x['name'])['status'], 'above_budget_before_aid')
    def test_cost_residency(self):
        rows = self.client.post('/api/compare-costs', json={'budget':10000,'residency':'out_of_district'}).json()['results']
        self.assertEqual(rows[0]['minimum'], 5421)
        self.assertEqual(self.client.post('/api/compare-costs', json={'budget':-1,'residency':'resident'}).status_code,422)

class ScholarshipTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_catalog_and_provenance(self):
        data = self.client.get('/api/scholarships/search').json()
        self.assertEqual(data['total'], 6)
        self.assertEqual(len({r['id'] for r in data['results']}), 6)
        self.assertTrue(all(r['source'].startswith('https://') and r['reviewed']=='2026-12-10' for r in data['results']))
        self.assertNotIn('open', {r['status'] for r in data['results']})

    def test_closed_cycle_and_unknown(self):
        rows = self.client.get('/api/scholarships/search', params={'status':'closed'}).json()['results']
        self.assertTrue({'cooke-transfer','nurse-corps'}.issubset({r['id'] for r in rows}))
        cooke = next(r for r in rows if r['id']=='cooke-transfer')
        self.assertEqual(cooke['closes'], '2026-12-09')
        self.assertEqual(cooke['maximum'], 55000)
        rows = self.client.get('/api/scholarships/search', params={'q':'HCC Foundation'}).json()['results']
        self.assertIn(rows[0]['status'], ('published_window','closed'))
        self.assertEqual(rows[0]['closes'], '2026-12-15')

    def test_scope_and_pathway(self):
        rows = self.client.get('/api/scholarships/search', params={'scope':'US','pathway':'transfer'}).json()['results']
        self.assertEqual({r['id'] for r in rows}, {'cooke-transfer','ptk-transfer','fsa-guide'})
        rows = self.client.get('/api/scholarships/search', params={'kind':'grant'}).json()['results']
        self.assertEqual([r['id'] for r in rows], ['teog'])

    def test_no_results_and_invalid_input(self):
        self.assertEqual(self.client.get('/api/scholarships/search',params={'q':'zzzz'}).json()['total'],0)
        self.assertEqual(self.client.get('/api/scholarships/search',params={'status':'open'}).status_code,422)
        self.assertEqual(self.client.get('/api/scholarships/search',params={'q':'x'*121}).status_code,422)

    def test_published_window_boundaries(self):
        from datetime import date
        from scholarship_intelligence import discover
        for day, expected in [(date(2026,6,14),'unverified'),(date(2026,6,15),'published_window'),(date(2026,12,15),'published_window'),(date(2026,12,16),'closed')]:
            self.assertEqual(discover(q='HCC Foundation',today=day)[0]['status'],expected)
        self.assertEqual(discover(q='Phi Theta Kappa',today=date(2026,12,10))[0]['status'],'unverified')

    def test_scholarship_interface_present(self):
        self.assertIn('id="Scholarship Intelligence"', self.client.get('/').text)


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_transfer_inventory(self):
        d = self.client.get('/api/transfer/status').json()
        self.assertEqual(d['count'],16)
        self.assertEqual(d['sending_institutions'],1)
        self.assertEqual(d['receiving_institutions'],9)

    def test_transfer_exact_scope(self):
        d = self.client.get('/api/transfer/search',params={'state':'TX','credential':'AAS','pathway':'nursing'}).json()
        self.assertEqual({r['id'] for r in d['results']},{'uh-nursing','lamar-nursing','hcu-nursing'})
        for r in d['results']:
            self.assertIsNone(r['credits_accepted'])
            self.assertIsNone(r['credits_applicable'])
            self.assertIsNone(r['agreement_current'])
            self.assertEqual(r['evidence_status'],'published_listing')
            self.assertTrue(r['source'].startswith('https://www.hccs.edu/'))

    def test_transfer_search_no_extrapolation(self):
        self.assertEqual(self.client.get('/api/transfer/search',params={'state':'LA'}).json()['total'],2)
        self.assertEqual(self.client.get('/api/transfer/search',params={'q':'zzzz'}).json()['total'],0)
        self.assertEqual(self.client.get('/api/transfer/search',params={'credential':'PhD'}).status_code,422)

    def test_credit_review_arithmetic(self):
        d=self.client.get('/api/transfer/credit-review',params={'completed':60,'accepted':54,'applicable':45}).json()
        self.assertEqual((d['not_accepted'],d['accepted_not_applicable'],d['not_applied']),(6,9,15))

    def test_credit_review_unknown_and_invalid(self):
        d=self.client.get('/api/transfer/credit-review',params={'completed':60}).json()
        self.assertIsNone(d['not_applied'])
        self.assertIsNone(d['not_accepted'])
        self.assertIsNone(d['accepted_not_applicable'])
        for p in ({'completed':60,'accepted':61},{'completed':60,'applicable':45},{'completed':60,'accepted':45,'applicable':46},{'completed':-1}):
            self.assertEqual(self.client.get('/api/transfer/credit-review',params=p).status_code,422)

    def test_transfer_resources_and_interface(self):
        d=self.client.get('/api/transfer/resources').json()
        self.assertEqual(len(d['results']),7)
        self.assertEqual(len(d['checks']),6)
        self.assertIn('id="Transfer Intelligence"',self.client.get('/').text)

if __name__ == '__main__':
    unittest.main()
