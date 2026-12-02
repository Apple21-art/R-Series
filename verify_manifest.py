"""SHA-256 package integrity; not an authenticity signature."""
import hashlib,json,sys
from pathlib import Path

def entries(root):
    return [dict(path=p.relative_to(root).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(root.rglob('*')) if p.is_file() and p!=root/'manifest.json' and '__pycache__' not in p.parts]
def write_manifest(root):
    (root/'manifest.json').write_text(json.dumps(entries(root),indent=2)+'\n')
def verify(root):
    expected={e['path']:e for e in json.loads((root/'manifest.json').read_text())}; actual={e['path']:e for e in entries(root)}
    missing=sorted(expected.keys()-actual.keys()); extra=sorted(actual.keys()-expected.keys()); changed=sorted(k for k in expected.keys()&actual.keys() if expected[k]!=actual[k])
    print(json.dumps(dict(files=len(expected),missing=missing,unexpected=extra,changed=changed,pass_=not(missing or extra or changed)),indent=2)); return not(missing or extra or changed)
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    if '--write' in sys.argv:write_manifest(root)
    else:sys.exit(0 if verify(root) else 1)
