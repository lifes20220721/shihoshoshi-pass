"""Compile and execute the actual native store dispatch policy without an Android device."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]

class NativeStoreLinks(unittest.TestCase):
    def test_dispatch_and_fallback(self):
        java_home = os.environ.get('JAVA_HOME', '/workspace/pass-java-runtime/usr/lib/jvm/java-21-openjdk-amd64')
        java = str(Path(java_home) / 'bin/java') if Path(java_home).exists() else 'java'
        with tempfile.TemporaryDirectory(prefix='pass-store-link-') as folder:
            subprocess.run([java, '-m', 'jdk.compiler/com.sun.tools.javac.Main', '-d', folder,
                            str(ROOT / 'android-templates/StorePageLauncher.java'),
                            str(ROOT / 'tests/jvm/StorePageLauncherTest.java')], check=True, capture_output=True)
            checked = subprocess.run([java, '-ea', '-cp', folder, 'com.pass.shared.StorePageLauncherTest'],
                                     check=True, capture_output=True, text=True)
            self.assertIn('6 native store dispatch checks passed', checked.stdout)
            print(checked.stdout.strip())

if __name__ == '__main__':
    unittest.main()
