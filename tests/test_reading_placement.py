import importlib.util
from pathlib import Path, PurePosixPath
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('reading_place',ROOT/'scripts/place-reading-content.py')
place=importlib.util.module_from_spec(spec);spec.loader.exec_module(place)

class FakeRemote:
    def __init__(self,files):self.files=dict(files);self.public_moves=[];self.backups=[];self.fail_stage=None;self.fail_backup=False
    def read_optional(self,path):return self.files.get(str(path))
    def reserve_batch(self,batch):
        if any(n.startswith(str(batch)+'/') for n in self.files):raise ValueError('Existing backup batch')
    def store_private(self,path,data):
        if self.fail_backup and '/backup/' in str(path):raise ValueError('Backup failure')
        assert str(path).startswith('.pass-placement/')
        self.files[str(path)]=data;self.backups.append(str(path))
    def move(self,source,target):
        if self.fail_stage is not None and str(target)==str(place.ROOT/self.fail_stage):
            self.fail_stage=None;raise ValueError('Injected placement failure')
        if str(target).startswith(str(place.ROOT)+'/'):self.public_moves.append(PurePosixPath(target).name)
        self.files[str(target)]=self.files.pop(str(source))
    def public_mode(self,path):pass

class PlacementTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.site=Path(self.temp.name)
        self.files={};self.manifest={'files':[]}
        for name in place.ORDER+[f'protected-{n}.txt' for n in range(76)]:
            body=('new:'+name).encode();(self.site/name).write_bytes(body)
            self.manifest['files'].append({'path':name,'bytes':len(body),'sha256':place.pre.sha(body)})
            if name not in place.pre.NEW:self.files[str(place.ROOT/name)]=('old:'+name).encode() if name in place.pre.MODIFIED else body
        self.batch=PurePosixPath('.pass-placement/test-unique-batch')
        self.remote=FakeRemote(self.files);self.report={}
    def tearDown(self):self.temp.cleanup()
    def run_place(self):place.place(self.remote,self.manifest,self.site,self.batch,self.report)
    def test_dedicated_account_and_home_relative_paths(self):
        self.assertEqual(place.FTP_ACCOUNT,'shihoshi@xs968799.xsrv.jp')
        self.assertEqual(str(place.ROOT),'shihoshoshipass.com/public_html')
        self.assertFalse(place.ROOT.is_absolute())
        self.assertEqual(place.Remote.path(PurePosixPath('.pass-placement/new/backup')) ,'.pass-placement/new/backup')
    def test_exact_order_and_all_originals_backed_up(self):
        self.run_place()
        self.assertEqual(self.report['placedFiles'],place.ORDER)
        self.assertEqual(self.remote.public_moves,place.ORDER)
        self.assertEqual(self.report['backupExistingFiles'],78)
        self.assertEqual(self.report['ftpsMatched'],95)
        for path,body in self.files.items():
            name=path.removeprefix(str(place.ROOT)+'/')
            self.assertEqual(self.remote.files[str(self.batch/'backup'/place.pre.DOMAIN/name)],body)
        inventory=__import__('json').loads(self.remote.files[str(self.batch/'before.json')])
        self.assertEqual(sum(not row['existed'] for row in inventory),17)
    def test_protected_mismatch_prevents_even_backup(self):
        self.remote.files[str(place.ROOT/'protected-0.txt')]=b'changed'
        with self.assertRaises(ValueError):self.run_place()
        self.assertEqual(self.remote.public_moves,[]);self.assertEqual(self.remote.backups,[])
    def test_unexpected_existing_new_filename_prevents_writes(self):
        self.remote.files[str(place.ROOT/'about.html')]=b'another page'
        with self.assertRaises(ValueError):self.run_place()
        self.assertEqual(self.remote.backups,[])
    def test_backup_failure_prevents_public_changes(self):
        self.remote.fail_backup=True
        with self.assertRaises(ValueError):self.run_place()
        self.assertEqual(self.remote.public_moves,[])
        self.assertEqual({k:v for k,v in self.remote.files.items() if k.startswith(str(place.ROOT))},self.files)
    def test_existing_private_batch_not_overwritten(self):
        self.remote.files[str(self.batch/'before.json')]=b'previous backup'
        with self.assertRaises(ValueError):self.run_place()
        self.assertEqual(self.remote.backups,[])
    def test_last_file_failure_restores_home_and_worker_without_deleting_new_pages(self):
        self.remote.fail_stage='service-worker.js'
        with self.assertRaises(ValueError):self.run_place()
        for name in place.pre.MODIFIED:self.assertEqual(self.remote.files[str(place.ROOT/name)],self.files[str(place.ROOT/name)])
        self.assertEqual(self.report['rollbackRestoredUpdates'],['index.html','service-worker.js'])
        self.assertEqual(set(self.report['newFilesLeftInPlace']),place.pre.NEW)
    def test_remote_path_guard_refuses_other_sites_settings_and_escape(self):
        for path in ['gyoseishoshipass.com/public_html/index.html','xs366651/index.html','shihoshoshipass.com/public_html/../private','/home/xs968799/secret','shihoshoshipass.com/public_html/evil\nQUIT']:
            with self.assertRaises(ValueError):place.Remote.path(path)
        self.assertEqual(place.Remote.path(place.ROOT/'index.html'),'shihoshoshipass.com/public_html/index.html')

if __name__=='__main__':unittest.main()
