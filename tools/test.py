#!/usr/bin/env python3
"""Compile the plugin against the SDK and the Android platform, and check the manifest."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from android_sdk import android_platform

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / 'kiosk-satellite-plugin.json').read_text())
entry = root / 'src' / (manifest['entryClass'].replace('.', '/') + '.java')
assert entry.is_file(), f'entry class source missing: {entry}'
keys = [s['key'] for s in manifest['settings']]
assert len(keys) == len(set(keys)), 'duplicate setting keys'
for capability in manifest['capabilities']:
    assert capability in {'overlay', 'host.read', 'host.control', 'ha', 'entities', 'dashboard.card', 'dashboard.template', 'screensaver', 'screensaver.mode'}, capability

dash = manifest.get('dashboard', {})
for kind, field in (('cards', 'template'), ('templates', 'template')):
    for item in dash.get(kind, []):
        f = root / 'assets' / item[field]
        assert f.is_file(), f'missing asset {f}'
        assert isinstance(json.loads(f.read_text()), dict), f'{f} is not a JSON object'
        assert f.stat().st_size <= (64 if kind == 'cards' else 128) * 1024, f'{f} too large'
if not (Path(os.environ.get('ANDROID_HOME', os.environ.get('ANDROID_SDK_ROOT', str(Path.home() / 'android-sdk')))) / 'platforms').exists():
    print('ok (manifest and assets only, no Android SDK here)')
    raise SystemExit(0)

java_home = os.environ.get('JAVA_HOME')
def tool(name):
    return str(Path(java_home) / 'bin' / name) if java_home else name
sdk_root = Path(os.environ.get('ANDROID_HOME', os.environ.get('ANDROID_SDK_ROOT', str(Path.home() / 'android-sdk'))))
platform = str(android_platform(sdk_root))
sources = [*sorted((root / 'sdk/src').rglob('*.java')), *sorted((root / 'src').rglob('*.java'))]
with tempfile.TemporaryDirectory(prefix='snooze-screensaver-test-') as directory:
    subprocess.run([tool('javac'), '--release', '8', '-cp', platform, '-d', directory, *map(str, sources)], check=True)
print('ok')
