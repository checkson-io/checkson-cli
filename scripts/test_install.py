"""Test the installer without network access or installing a released binary."""
import hashlib
import io
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

INSTALLER = Path(__file__).resolve().parents[1] / 'install.sh'


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.target = self.root / 'install with spaces'
        self.target.mkdir()
        self.binary = self.target / 'checkson'
        self.binary.write_text('previous version')
        self.env = dict(os.environ, PATH=f'{self.bin}{os.pathsep}{os.environ["PATH"]}',
                        CHECKSON_INSTALL_DIR=str(self.target), CHECKSON_VERSION='',
                        FIXTURES=str(self.root), TEST_OS='Linux', TEST_ARCH='x86_64')
        self.executable('uname', '#!/bin/sh\ncase "$1" in -s) echo "$TEST_OS";; -m) echo "$TEST_ARCH";; esac\n')
        self.executable('curl', '''#!/bin/sh
set -eu
out=
while [ "$#" -gt 0 ]; do
    case "$1" in
        --output) out=$2; shift 2 ;;
        --write-out|--retry|--proto|--proto-redir) shift 2 ;;
        --*) shift ;;
        *) url=$1; shift ;;
    esac
done
case "$url" in
    */releases/latest) printf 'https://github.com/checkson-io/checkson-cli/releases/tag/v1.0.18' ;;
    *) cp "$FIXTURES/${url##*/}" "$out" ;;
esac
''')

    def executable(self, name, content):
        p = self.bin / name
        p.write_text(content)
        p.chmod(0o755)

    def fixture(self, platform='linux_amd64', bad_checksum=False, symlink=False):
        archive = self.root / f'checkson-cli_1.0.18_{platform}.tar.gz'
        with tarfile.open(archive, 'w:gz') as tar:
            info = tarfile.TarInfo('checkson')
            if symlink:
                info.type = tarfile.SYMTYPE
                info.linkname = '/bin/sh'
                tar.addfile(info)
            else:
                data = b'#!/bin/sh\necho fixture\n'
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
        digest = '0' * 64 if bad_checksum else hashlib.sha256(archive.read_bytes()).hexdigest()
        (self.root / 'checksums.txt').write_text(f'{digest}  {archive.name}\n')

    def run_installer(self, success=True):
        result = subprocess.run(['sh', str(INSTALLER)], env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        self.assertFalse(list(self.target.glob('.checkson.*')))
        if not success:
            self.assertEqual(self.binary.read_text(), 'previous version')
        return result

    def test_platforms(self):
        for system, machine, platform in [('Linux', 'x86_64', 'linux_amd64'),
                                           ('Linux', 'aarch64', 'linux_arm64'),
                                           ('Linux', 'i686', 'linux_386'),
                                           ('Darwin', 'x86_64', 'darwin_amd64'),
                                           ('Darwin', 'arm64', 'darwin_arm64')]:
            with self.subTest(platform=platform):
                self.env.update(TEST_OS=system, TEST_ARCH=machine)
                self.fixture(platform)
                result = self.run_installer()
                self.assertTrue(os.access(self.binary, os.X_OK))
                self.assertIn('PATH', result.stdout)

    def test_pinned_version(self):
        self.env['CHECKSON_VERSION'] = 'v1.0.18'
        self.fixture()
        self.run_installer()

    def test_checksum_mismatch(self):
        self.fixture(bad_checksum=True)
        self.run_installer(False)

    def test_missing_checksum(self):
        self.fixture()
        (self.root / 'checksums.txt').write_text('')
        self.run_installer(False)

    def test_download_failure(self):
        self.run_installer(False)

    def test_symlink_binary(self):
        self.fixture(symlink=True)
        self.run_installer(False)

    def test_unsupported_platforms(self):
        for system, machine in [('FreeBSD', 'x86_64'), ('Linux', 'riscv64'), ('Darwin', 'i386')]:
            with self.subTest(system=system, machine=machine):
                self.env.update(TEST_OS=system, TEST_ARCH=machine)
                self.run_installer(False)

    def test_invalid_version(self):
        self.env['CHECKSON_VERSION'] = '../invalid'
        self.run_installer(False)


if __name__ == '__main__':
    unittest.main()
