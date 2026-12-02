"""Dependency-free checks of release file structure and Python syntax."""
from pathlib import Path
import json, ast
root=Path(__file__).resolve().parents[1]
for name in ('frontend/app.json','frontend/package.json','frontend/eas.json'):
    json.loads((root/name).read_text())
for name in ('backend/main.py','tests/test_api.py'):
    ast.parse((root/name).read_text(),filename=name)
for f in ['frontend/app/(tabs)/index.js','frontend/app/(tabs)/mood.js','frontend/app/(tabs)/vlog.js','frontend/app/(tabs)/gps.js','frontend/lib/background.js','frontend/eas.json','render.yaml','backend/requirements.txt']:
    assert (root/f).is_file(), f'Missing {f}'
backend=(root/'backend/main.py').read_text()
for path in ['/api/sentiments','/api/gps','/api/vlogs','/api/stats','/export','/health']:
    assert path in backend, f'Missing route {path}'
assert 'apk' in (root/'frontend/eas.json').read_text()
print('EmoGo artifact static validation passed')
