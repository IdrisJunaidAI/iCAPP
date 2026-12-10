import unittest
from fastapi.testclient import TestClient
from main import app, PROGRAM_INDEX
from program_intelligence import cip6, award, select_codes

class ProgramTests(unittest.TestCase):
    def setUp(self):self.c=TestClient(app)
    def test_code_normalization(self):
        self.assertEqual(cip6('51.3801'),'513801')
        self.assertEqual(cip6('513901.0'),'513901')
        self.assertEqual(cip6('99.0000'),'')
        self.assertEqual(award('20.0'),'20')
    def test_index(self):
        d=self.c.get('/api/programs/status').json()
        self.assertTrue(d['ready'])
        self.assertGreater(d['records'],10000)
        self.assertEqual(sum(map(len,PROGRAM_INDEX['groups'].values())),d['records'])
    def test_nursing(self):
        r=self.c.get('/api/programs/search',params={'q':'registered nursing','credential':'3','state':'TX'})
        self.assertEqual(r.status_code,200)
        d=r.json();self.assertGreater(d['total'],0)
        self.assertTrue(all(x['cip']=='513801' and x['credential']=='3' and x['state']=='TX' and x['awards']>0 for x in d['results']))
    def test_computer(self):
        d=self.c.get('/api/programs/search',params={'q':'computer science','credential':'5','limit':2}).json()
        self.assertGreater(d['total'],2)
        self.assertEqual(len(d['results']),2)
        self.assertTrue(all(x['cip']=='110701' and x['credential']=='5' for x in d['results']))
        p=self.c.get('/api/programs/search',params={'q':'computer science','credential':'5','limit':2,'page':2}).json()
        self.assertNotEqual(d['results'],p['results'])
    def test_unknown(self):
        self.assertEqual(self.c.get('/api/programs/search',params={'q':'zzzznone'}).json()['total'],0)
        self.assertEqual(self.c.get('/api/programs/search',params={'q':'nursing','credential':'15'}).status_code,422)
    def test_resources(self):
        d=self.c.get('/api/advisor/resources',params={'topic':'nursing'}).json()
        self.assertEqual(len(d['results']),4)
        self.assertTrue(all(x['url'].startswith('https://') and x['topic']=='nursing' for x in d['results']))
if __name__=='__main__':unittest.main()
