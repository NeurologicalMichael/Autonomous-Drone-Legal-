"""Verify all SHA-256 files listed in the extracted release manifest."""
from pathlib import Path
import hashlib,sys
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]
def check(line):
 digest,name=line.split('  ',1);p=(root/name).resolve()
 if not p.is_relative_to(root):raise SystemExit('Invalid path in manifest: '+name)
 return name if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest else None
lines=(root/'MANIFEST.sha256').read_text().splitlines()
with ThreadPoolExecutor(max_workers=16) as pool:failures=[name for name in pool.map(check,lines) if name]
checked=len(lines)
print('PASS' if not failures else 'FAIL',checked,'listed files checked')
for name in failures:print(name)
sys.exit(bool(failures))
