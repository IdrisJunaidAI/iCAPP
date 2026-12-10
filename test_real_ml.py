import unittest
from fastapi.testclient import TestClient
from main import app, CATALOG, REAL_MODEL
from real_ml import fingerprint, raw_features, vector, segment, similar

class NationalModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not CATALOG or not REAL_MODEL: raise RuntimeError('National catalog and fitted model required')
        cls.client=TestClient(app)
        cls.anchor=next(s for s in CATALOG['institutions'] if s['level']=='2' and raw_features(s) is not None)
        cls.missing=next(s for s in CATALOG['institutions'] if raw_features(s) is None)
    def test_catalog_and_model(self):
        d=self.client.get('/api/national/status').json()
        m=self.client.get('/api/real/model').json()
        self.assertTrue(d['ready'] and m['ready'])
        self.assertEqual(d['count'],len(CATALOG['institutions']))
        self.assertEqual(m['catalog_sha256'],fingerprint(CATALOG))
        self.assertEqual(m['train_count']+m['test_count'],m['complete_count'])
        self.assertEqual(m['complete_count']+m['excluded_count'],d['count'])
        self.assertGreaterEqual(m['test_silhouette'],-1)
        self.assertLessEqual(m['test_silhouette'],1)
        self.assertEqual(m['holdout_inference_agreement'],1)
    def test_similar(self):
        d=self.client.get('/api/real/similar',params={'id':self.anchor['id'],'limit':10}).json()
        self.assertEqual(len(d['results']),10)
        self.assertTrue(all(s['id']!=self.anchor['id'] and s['level']==self.anchor['level'] for s in d['results']))
        ds=[s['distance'] for s in d['results']]
        self.assertEqual(ds,sorted(ds))
        self.assertEqual(d['anchor']['cluster'],segment(vector(self.anchor,REAL_MODEL),REAL_MODEL)+1)
    def test_nursing_state_filter(self):
        d=self.client.get('/api/real/similar',params={'id':self.anchor['id'],'state':'TX','category':'nursing','same_level':False}).json()
        self.assertTrue(d['results'])
        self.assertTrue(all(s['state']=='TX' and s['nursing'] for s in d['results']))
    def test_missing_anchor(self):
        self.assertEqual(self.client.get('/api/real/similar',params={'id':self.missing['id']}).status_code,422)
        self.assertEqual(self.client.get('/api/real/similar',params={'id':'999999999999'}).status_code,404)
        self.assertEqual(self.client.get('/api/real/similar',params={'id':'bad'}).status_code,422)
    def test_discovery_keeps_missing(self):
        d=self.client.get('/api/national/search',params={'q':self.missing['name'],'limit':100}).json()
        self.assertTrue(any(s['id']==self.missing['id'] for s in d['results']))
if __name__=='__main__': unittest.main()
