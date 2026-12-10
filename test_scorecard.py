import csv, tempfile, unittest, zipfile
from pathlib import Path
from import_scorecard import build, cip_code, validate, STATES, build_ipeds, nursing_cip

class ScorecardTests(unittest.TestCase):
    def test_cip_formats(self):
        for value in ('51.38','5138','5138.0'):
            self.assertEqual(cip_code(value),'5138')
        self.assertEqual(cip_code('51.39'),'5139')
        self.assertEqual(cip_code('PrivacySuppressed'),'')
    def test_join_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.zip',Path(d)/'b.zip'
            with zipfile.ZipFile(a,'w') as z:
                z.writestr('i.csv','UNITID,INSTNM,STABBR,PREDDEG,HIGHDEG,CURROPER,TUITIONFEE_IN\n100,Example A,TX,2,2,1,PrivacySuppressed\n200,Closed,CA,2,2,0,200\n300,Outside,PR,2,2,1,300\n')
            with zipfile.ZipFile(b,'w') as z:
                z.writestr('p.csv','UNITID,CIPCODE,CREDLEV,CIPDESC\n100,51.38,3,Nursing\n100,5138.0,3,Nursing\n200,51.39,2,Nursing\n')
            schools=build(a,b)['institutions']
            self.assertEqual(len(schools),1)
            self.assertIsNone(schools[0]['tuition_in'])
            self.assertEqual(len(schools[0]['nursing']),1)
            with self.assertRaises(ValueError):
                validate({'institutions':schools})
    def test_coverage_gate(self):
        schools=[{'state':state,'nursing':[1]} for state in STATES for _ in range(20)]
        self.assertEqual(len(validate({'institutions':schools})['institutions']),1020)
    def test_ipeds_join(self):
        with tempfile.TemporaryDirectory() as d:
            a,b,c=Path(d)/'hd.zip',Path(d)/'c.zip',Path(d)/'cost.zip'
            with zipfile.ZipFile(a,'w') as z:
                z.writestr('hd.csv','UNITID,INSTNM,STABBR,ICLEVEL,CYACTIVE\n100,Example A,TX,2,1\n200,Example B,CA,1,1\n300,Closed,CA,1,0\n')
            with zipfile.ZipFile(b,'w') as z:
                z.writestr('c.csv','UNITID,CIPCODE,AWLEVEL,CTOTALT\n100,51.3801,3,12\n100,513801.0,3,12\n200,51.3901,2,0\n')
            with zipfile.ZipFile(c,'w') as z:
                z.writestr('cost.csv','UNITID,TUITION2,TUITION3\n100,2000,4000\n200,-1,-1\n')
            schools=build_ipeds(a,b,c)['institutions']
            self.assertEqual(len(schools),2)
            self.assertEqual(schools[0]['level'],'2')
            self.assertEqual(len(schools[0]['nursing']),1)
            self.assertEqual(schools[0]['tuition_in'],2000)
            self.assertIsNone(schools[1]['tuition_in'])
            self.assertFalse(schools[1]['nursing'])
if __name__=='__main__': unittest.main()
