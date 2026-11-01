import pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from v18CandidateCheck import check
class V18CandidateTests(unittest.TestCase):
 def test_bounded_candidate_gate(self):
  r=check();self.assertEqual(r['baseEntries'],948);self.assertEqual(r['status'],'candidate-not-locked');self.assertEqual(r['grammarAndOldEntries'],'unchanged')
if __name__=='__main__':unittest.main()
