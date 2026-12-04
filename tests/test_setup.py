"""Trust-boundary regressions for the production setup entry point; no services."""
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SETUP_SOURCE = (ROOT / 'scripts/setup.py').read_text()
ARCHIVE = 'omarchy-automations-0.1.0-dev-linux-amd64.tar.gz'


class VerifiedBeforeInstall(Exception):
    pass


class SetupTrustTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.trusted = self.package('trusted', b'reviewed runtime fixture')
        self.altered = self.package('altered', b'changed runtime fixture')
        self.pin = hashlib.sha256(self.trusted.read_bytes()).hexdigest()
        script = self.root / 'setup.py'
        script.write_text(re.sub(r"^PINNED_ARCHIVE_SHA256 = '[0-9a-f]{64}'$",
                                 f"PINNED_ARCHIVE_SHA256 = '{self.pin}'", SETUP_SOURCE, flags=re.MULTILINE))
        spec = importlib.util.spec_from_file_location('setup_trust_fixture', script)
        self.setup = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.setup)

    def package(self, name, payload):
        archive = self.root / name / ARCHIVE
        archive.parent.mkdir()
        # Both package metadata and its sidecar match the altered bytes. Those
        # checks alone cannot establish publisher authenticity.
        metadata = dict(product='Omarchy Automations', platform='linux-amd64',
                        files={'build/quatrrod': hashlib.sha256(payload).hexdigest()})
        with tarfile.open(archive, 'w:gz') as bundle:
            for relative, raw in [('build/quatrrod', payload), ('release.json', json.dumps(metadata).encode())]:
                member = tarfile.TarInfo('omarchy-automations-0.1.0-dev/' + relative)
                member.size = len(raw)
                bundle.addfile(member, io.BytesIO(raw))
        archive.with_name(archive.name + '.sha256').write_text(
            hashlib.sha256(archive.read_bytes()).hexdigest() + '  ' + ARCHIVE + '\n')
        return archive

    def main(self, *args):
        with patch.object(sys, 'argv', ['setup.py', *args]), \
             patch.object(self.setup.os, 'geteuid', return_value=1000), \
             patch.object(self.setup.platform, 'system', return_value='Linux'), \
             patch.object(self.setup.platform, 'machine', return_value='x86_64'):
            self.setup.main()

    def test_altered_offline_package_rejected_before_extract_or_service_changes(self):
        # Confirm this is the reported self-consistent forgery, not a corrupt tar.
        self.setup.extract_verified(self.altered, self.altered.with_name(ARCHIVE + '.sha256'), self.root / 'inspection')
        for flags in ([], ['--update'], ['--staging-root', str(self.root / 'home')],
                      ['--staging-root', str(self.root / 'home'), '--update']):
            with self.subTest(flags=flags), \
                 patch.object(self.setup, 'extract_verified', side_effect=AssertionError('untrusted extraction')) as extract, \
                 patch.object(self.setup, 'download') as download, \
                 patch.object(self.setup.subprocess, 'run') as commands:
                with self.assertRaisesRegex(ValueError, 'SHA256 pinned in this checkout'):
                    self.main('--archive', str(self.altered), *flags)
                extract.assert_not_called()
                download.assert_not_called()
                commands.assert_not_called()
                self.assertFalse((self.root / 'home').exists())

    def test_trusted_offline_package_uses_private_snapshot(self):
        original = self.trusted.read_bytes()
        verify = self.setup.verify_pinned_archive
        def replace_source_after_verification(archive):
            verify(archive)
            self.trusted.write_bytes(self.altered.read_bytes())
            self.trusted.with_name(ARCHIVE + '.sha256').write_bytes(self.altered.with_name(ARCHIVE + '.sha256').read_bytes())
        def extract(archive, checksum, destination):
            self.assertNotEqual(archive, self.trusted)
            self.assertEqual(archive.read_bytes(), original)
            self.assertEqual(checksum.read_text().split()[0], self.pin)
            self.assertEqual(archive.parent.stat().st_mode & 0o777, 0o700)
            raise VerifiedBeforeInstall()
        with patch.object(self.setup, 'verify_pinned_archive', side_effect=replace_source_after_verification), \
             patch.object(self.setup, 'extract_verified', side_effect=extract), \
             patch.object(self.setup, 'download') as download:
            with self.assertRaises(VerifiedBeforeInstall):
                self.main('--archive', str(self.trusted))
            download.assert_not_called()

    def test_online_and_offline_share_the_trust_anchor(self):
        for source in (self.trusted, self.altered):
            def download(name, destination, limit):
                destination.write_bytes((source.parent / name).read_bytes())
            with self.subTest(source=source.name), \
                 patch.object(self.setup, 'download', side_effect=download), \
                 patch.object(self.setup, 'extract_verified', side_effect=VerifiedBeforeInstall) as extract:
                if source == self.trusted:
                    with self.assertRaises(VerifiedBeforeInstall):
                        self.main()
                    extract.assert_called_once()
                else:
                    with self.assertRaisesRegex(ValueError, 'SHA256 pinned in this checkout'):
                        self.main()
                    extract.assert_not_called()

    def test_offline_size_limit_precedes_verification(self):
        with patch.object(self.setup, 'MAX_ARCHIVE', 4), \
             patch.object(self.setup, 'verify_pinned_archive') as verify, \
             patch.object(self.setup, 'extract_verified') as extract:
            with self.assertRaisesRegex(ValueError, 'size limit'):
                self.main('--archive', str(self.trusted))
            verify.assert_not_called()
            extract.assert_not_called()

    def test_offline_fifo_refused_without_blocking(self):
        fifo = self.root / 'pipe.tar.gz'
        os.mkfifo(fifo)
        with self.assertRaisesRegex(ValueError, 'regular files'):
            self.main('--archive', str(fifo))

    def test_oversized_checksum_refused(self):
        self.trusted.with_name(ARCHIVE + '.sha256').write_bytes(b'x' * 4097)
        with self.assertRaisesRegex(ValueError, 'size limit'):
            self.main('--archive', str(self.trusted))

    def test_checksum_still_checked_after_pin(self):
        self.trusted.with_name(ARCHIVE + '.sha256').write_text('0' * 64 + '  ' + ARCHIVE + '\n')
        with patch.object(self.setup.subprocess, 'run') as commands:
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                self.main('--archive', str(self.trusted))
            commands.assert_not_called()
