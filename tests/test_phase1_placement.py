import importlib.util,json,tempfile,unittest
from pathlib import Path,PurePosixPath
from unittest.mock import patch
from test_reading_placement import FakeRemote
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('phase1',R/'scripts/place-phase1.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Phase1Placement(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.site=Path(self.tmp.name);self.batch=PurePosixPath('.pass-placement/test-phase1');self.report={}
  self.originals={};self.manifest={'files':[]};base={'files':[]}
  for n in m.ORDER:
   if n=='.htaccess':continue
   before=('old:'+n).encode();after=('new:'+n).encode();self.originals[str(m.ROOT/n)]=before;(self.site/n).write_bytes(after)
   base['files'].append({'path':n,'sha256':m.sha(before),'bytes':len(before)});self.manifest['files'].append({'path':n,'sha256':m.sha(after),'bytes':len(after)})
  self.originals[str(m.ROOT/'ads.txt')]=b'protected ads'
  self.remote=FakeRemote(self.originals)
  self.base=patch.object(m,'BASE',base);self.ad=patch.object(m,'AD_SHA',m.sha(b'protected ads'));self.base.start();self.ad.start()
 def tearDown(self):self.base.stop();self.ad.stop();self.tmp.cleanup()
 def run_place(self):return m.place(self.remote,self.manifest,self.site,self.batch,m.inspect_htaccess(None),self.report)
 def test_order_and_private_backup(self):
  self.run_place();self.assertEqual(self.report['placedFiles'],m.ORDER);self.assertEqual(self.report['productionPublicFilesWritten'],21);self.assertTrue(self.report['backupReadbackVerified'])
  self.assertEqual(self.remote.public_moves,m.ORDER)
  for name,body in self.originals.items():self.assertEqual(self.remote.files[str(self.batch/'backup'/m.DOMAIN/name.removeprefix(str(m.ROOT)+'/'))],body)
 def test_baseline_drift_prevents_public_and_private_writes(self):
  self.remote.files[str(m.ROOT/'index.html')]=b'unexpected'
  with self.assertRaises(ValueError):self.run_place()
  self.assertEqual(self.remote.public_moves,[]);self.assertEqual(self.remote.backups,[])
 def test_backup_failure_prevents_public_writes(self):
  self.remote.fail_backup=True
  with self.assertRaises(ValueError):self.run_place()
  self.assertEqual(self.remote.public_moves,[])
 def test_failure_on_last_worker_restores_all_files_and_new_htaccess(self):
  self.remote.fail_stage='service-worker.js'
  with self.assertRaises(ValueError):self.run_place()
  for name,body in self.originals.items():self.assertEqual(self.remote.files[name],body)
  self.assertNotIn(str(m.ROOT/'.htaccess'),self.remote.files)
 def test_existing_php_config_is_preserved(self):
  data=b'AddHandler application/x-httpd-php83 .php\n';self.remote.files[str(m.ROOT/'.htaccess')]=data
  m.place(self.remote,self.manifest,self.site,self.batch,m.inspect_htaccess(data),self.report)
  self.assertTrue(self.remote.files[str(m.ROOT/'.htaccess')].endswith(data))
 def test_conflicting_existing_redirect_refuses_writes(self):
  data=b'Redirect 301 / https://example.test/';self.remote.files[str(m.ROOT/'.htaccess')]=data
  with self.assertRaises(ValueError):m.place(self.remote,self.manifest,self.site,self.batch,m.inspect_htaccess(data),self.report)
  self.assertEqual(self.remote.backups,[])
 def test_app_policy_or_ads_drift_is_not_overwritten(self):
  self.remote.files[str(m.ROOT/'ads.txt')]=b'changed'
  with self.assertRaises(ValueError):self.run_place()
  self.assertEqual(self.remote.public_moves,[])
if __name__=='__main__':unittest.main()
