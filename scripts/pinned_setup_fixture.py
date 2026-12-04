"""Test-only checkout fixtures for locally built, unpublished archives."""
import hashlib
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def pin_fixture(script, archive):
    # Tests may establish their own trust anchor in a disposable checkout, never
    # mutate the reviewed checkout or add a production verification bypass.
    if script.resolve().is_relative_to(ROOT):
        raise ValueError('Test pin must be outside the source checkout')
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    source, count = re.subn(r"^PINNED_ARCHIVE_SHA256 = '[0-9a-f]{64}'$",
                           f"PINNED_ARCHIVE_SHA256 = '{digest}'", script.read_text(), flags=re.MULTILINE)
    if count != 1:
        raise ValueError('Expected one checkout pin in test fixture')
    script.write_text(source)
