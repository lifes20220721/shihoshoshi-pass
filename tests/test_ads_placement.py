import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('ads_place',Path(__file__).resolve().parents[1]/'scripts/place-ads-txt.py')
ads=importlib.util.module_from_spec(spec);spec.loader.exec_module(ads)

class Remote:
    def __init__(self,old=None,appeared=False):self.old=old;self.writes=[];self.appeared=appeared
    def read_optional(self,path):return self.old
    def create_ads(self,body):
        if self.appeared:raise ValueError('Concurrent creation')
        self.writes.append(body);self.old=body

class Tests(unittest.TestCase):
    def test_create_exact_single_line(self):
        r=Remote();self.assertTrue(ads.ensure_ads(r,ads.BODY));self.assertEqual(r.writes,[ads.BODY]);self.assertEqual(len(ads.BODY.splitlines()),1)
    def test_identical_existing_is_not_written(self):
        r=Remote(ads.BODY);self.assertFalse(ads.ensure_ads(r,ads.BODY));self.assertEqual(r.writes,[])
    def test_different_existing_is_never_overwritten(self):
        r=Remote(b'another publisher\n')
        with self.assertRaises(ValueError):ads.ensure_ads(r,ads.BODY)
        self.assertEqual(r.writes,[]);self.assertEqual(r.old,b'another publisher\n')
    def test_wrong_source_and_concurrent_creation_stop(self):
        r=Remote()
        with self.assertRaises(ValueError):ads.ensure_ads(r,b'wrong publisher\n')
        self.assertEqual(r.writes,[])
        r=Remote(appeared=True)
        with self.assertRaises(ValueError):ads.ensure_ads(r,ads.BODY)
        self.assertEqual(r.writes,[])

if __name__=='__main__':unittest.main()
