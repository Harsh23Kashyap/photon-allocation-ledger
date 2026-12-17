"""Publish only runtime assets, excluding source papers and private working files."""
from pathlib import Path
import shutil,hashlib,json
root=Path(__file__).resolve().parents[1];out=root/'_site'
if out.exists():shutil.rmtree(out)
out.mkdir()
files=['index.html','app.mjs']
files += [str(p.relative_to(root/'site')) for p in sorted((root/'site/data').rglob('*.json'))]
files += [str(p.relative_to(root/'site')) for p in sorted((root/'site/fonts').rglob('*')) if p.is_file()]
manifest={}
for name in files:
    src=root/'site'/name;target=out/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target);manifest[name]=hashlib.sha256(src.read_bytes()).hexdigest()
(root/'publication-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'Built {len(manifest)} allowlisted runtime bodies.')
