"""Check that the code payload has no data, archives, figures, results or symlinks."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
ALLOWED_JSON={'inputs_required.json'}
BAD_EXT={'.csv','.tsv','.parquet','.xls','.xlsx','.ods','.zip','.pdf','.png','.jpg','.jpeg','.sqlite','.db','.pkl','.pickle','.npy','.npz','.rds','.rdata'}
BAD_DIR={'data','private-data','private_data','inputs','results','work','source_figures','census'}
errors=[]
for p in ROOT.rglob('*'):
    r=p.relative_to(ROOT)
    if any(x in {'.git','__pycache__'} for x in r.parts):continue
    if p.is_symlink():errors.append(str(r)+': symlink')
    if any(x.lower() in BAD_DIR for x in r.parts[:-1]):errors.append(str(r)+': data directory')
    if p.is_file() and (p.suffix.lower() in BAD_EXT or (p.suffix.lower()=='.json' and str(r) not in ALLOWED_JSON)):
        errors.append(str(r)+': data-bearing file type')
if errors:
    print('\n'.join(errors));sys.exit(1)
print('Code-only release boundary passed.')
