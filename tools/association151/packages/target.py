"""Run the historical 1.5.1 fixtures or the maintenance release on fresh media."""
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from banked_version import VERSION
import os

version = os.environ.get('EXPECTED_VERSION', '1.5.1')
if version not in ('1.5.1', VERSION):
    raise ValueError('Unsupported package version '+version)
version_pattern = re.escape(version)
current = version == VERSION
revision = '1ecec959d5ec92bd44ffeb64607a83029c8b5fbd' if current else '15025239a52890595104f8063cd0a9e5e1f5dda0'
previous = '1.5.1' if current else '1.5'
suffix = '' if current else '-15025239'


def kit(root, name):
    return root/('packages' if current else 'unpacked'+suffix)/f'BetterCPM-Banked-{version}-{name}'
