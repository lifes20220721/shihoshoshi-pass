import importlib.util,tempfile,unittest
from pathlib import Path,PurePosixPath
from unittest.mock import patch
from test_reading_placement import FakeRemote
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('layout',R/'scripts/place-layout.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class LayoutPlacement(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.site=Path(self.tmp.name);self.batch=PurePosixPath('.pass-placement/test-layout');self.report={};self.originals={};self.manifest={'files':[]};base={'files':[],'protectedSpecial':{'.htaccess':m.sha(b'keep redirects')}}
  for n in [*m.ORDER,'app-privacy/shihoshoshi.html']:
   b=('old:'+n).encode();new=('new:'+n).encode() if n in m.ORDER else b
   file=self.site/n;file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(new)
   self.originals[str(m.ROOT/n)]=b;base['files'].append({'path':n,'bytes':len(b),'sha256':m.sha(b)});self.manifest['files'].append({'path':n,'bytes':len(new),'sha256':m.sha(new)})
  self.originals[str(m.ROOT/'ads.txt')]=b'keep ads';self.originals[str(m.ROOT/'.htaccess')]=b'keep redirects';self.remote=FakeRemote(self.originals)
  self.patchbase=patch.object(m,'BASE',base);self.patchad=patch.object(m,'AD_SHA',m.sha(b'keep ads'));self.patchbase.start();self.patchad.start()
 def tearDown(self):self.patchbase.stop();self.patchad.stop();self.tmp.cleanup()
 def place(self):m.place(self.remote,self.manifest,self.site,self.batch,self.report)
 def test_exact_order_and_all_originals_backed_up(self):
  self.place();self.assertEqual(self.report['placedFiles'],m.ORDER);self.assertEqual(self.report['productionPublicFilesWritten'],21)
  self.assertEqual(self.remote.public_moves,m.ORDER);self.assertEqual(self.report['backupExistingFiles'],len(self.originals));self.assertFalse(self.report['serverConfigChanged'])
  for n,b in self.originals.items():self.assertEqual(self.remote.files[str(self.batch/'backup'/m.DOMAIN/n.removeprefix(str(m.ROOT)+'/'))],b)
 def test_redirect_and_ads_are_never_written(self):
  self.place()
  for n in ['.htaccess','ads.txt']:self.assertEqual(self.remote.files[str(m.ROOT/n)],self.originals[str(m.ROOT/n)]);self.assertNotIn(n,self.remote.public_moves)
 def test_changed_redirect_blocks_before_backup(self):
  self.remote.files[str(m.ROOT/'.htaccess')]=b'other rules'
  with self.assertRaises(ValueError):self.place()
  self.assertEqual(self.remote.backups,[]);self.assertEqual(self.remote.public_moves,[])
 def test_protected_app_policy_blocks_before_backup(self):
  self.remote.files[str(m.ROOT/'app-privacy/shihoshoshi.html')]=b'other policy'
  with self.assertRaises(ValueError):self.place()
  self.assertEqual(self.remote.backups,[])
 def test_backup_failure_has_zero_public_writes(self):
  self.remote.fail_backup=True
  with self.assertRaises(ValueError):self.place()
  self.assertEqual(self.remote.public_moves,[])
 def test_worker_failure_restores_all_changed_files(self):
  self.remote.fail_stage='service-worker.js'
  with self.assertRaises(ValueError):self.place()
  for n,b in self.originals.items():self.assertEqual(self.remote.files[n],b)
  self.assertEqual(self.report['rollbackRestored'][-1],'service-worker.js')
if __name__=='__main__':unittest.main()
