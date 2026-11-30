"""Build clean release archives with Python's standard library."""
from pathlib import Path
import zipfile
ROOT = Path(__file__).resolve().parents[1]
with zipfile.ZipFile(ROOT.parent/'packforge-0.1.0.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ('__init__.py','LICENSE'):
        z.write(ROOT/'packforge'/name,'packforge/'+name)
with zipfile.ZipFile(ROOT.parent/'PackForge-source-0.1.0.zip','w',zipfile.ZIP_DEFLATED) as z:
    for path in ROOT.rglob('*'):
        rel = path.relative_to(ROOT)
        if path.is_file() and not any(p in {'.git','__pycache__','test-output'} for p in rel.parts) and path.suffix not in {'.pyc','.blend1'}:
            z.write(path,Path('PackForge')/rel)
print('PackForge release archives built')
