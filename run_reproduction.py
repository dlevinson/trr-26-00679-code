"""Run the existing models against external private inputs without copying data into code."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parent
def outside_code(value):
    p=Path(value).expanduser().resolve()
    if p==ROOT or ROOT in p.parents:raise ValueError("Data and work paths must be outside the code repository")
    return p
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data-root',default=os.environ.get('WINGROVE_DATA_ROOT'))
    ap.add_argument('--work-root',required=True)
    args=ap.parse_args()
    if not args.data_root:ap.error('--data-root or WINGROVE_DATA_ROOT is required')
    inputs=outside_code(args.data_root);work=outside_code(args.work_root)
    if not inputs.is_dir():raise FileNotFoundError(inputs)
    if work==inputs or inputs in work.parents:raise ValueError("Use a work directory separate from the immutable input archive")
    manifest=inputs/'SHA256SUMS.txt'
    for line in manifest.read_text().splitlines():
        digest,name=line.split('  ',1);f=(inputs/name).resolve()
        if inputs not in f.parents:raise ValueError("Unsafe manifest path")
        if hashlib.sha256(f.read_bytes()).hexdigest()!=digest:raise ValueError(f"Input checksum mismatch: {name}")
    work.mkdir(parents=True,exist_ok=False)
    for name in json.loads((ROOT/'inputs_required.json').read_text())['required']:
        src=inputs/name
        if not src.exists():raise FileNotFoundError(src)
        (work/name).symlink_to(src,target_is_directory=src.is_dir())
    env=os.environ.copy();env['WINGROVE_DATA_ROOT']=str(inputs);env['WINGROVE_WORK_ROOT']=str(work);env['PYTHONDONTWRITEBYTECODE']='1'
    stages=['recover_vector_data.py','prepare_reconstruction.py','refit_existing.py','fit_prediction_checks.py','check_reported_coefficients.py','verify_pennsylvania_public.py']
    for name in stages:subprocess.run([sys.executable,str(ROOT/'src'/name)],env=env,check=True,cwd=work)
    print(f"Completed six reproduction stages. Outputs remain private at {work}")
if __name__=='__main__':main()
