"""Regenerate the sixteen revised vector figures using external private inputs."""
from pathlib import Path
import argparse,hashlib,os,subprocess,sys
from run_reproduction import outside_code
ROOT=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data-root',required=True)
    ap.add_argument('--work-root',required=True)
    args=ap.parse_args()
    inputs=outside_code(args.data_root);work=outside_code(args.work_root)
    if work==inputs or inputs in work.parents:raise ValueError('Use a separate external work directory')
    for line in (inputs/'SHA256SUMS.txt').read_text().splitlines():
        digest,name=line.split('  ',1);f=(inputs/name).resolve()
        if inputs not in f.parents:raise ValueError('Unsafe manifest path')
        if hashlib.sha256(f.read_bytes()).hexdigest()!=digest:raise ValueError(f'Input checksum mismatch: {name}')
    work.mkdir(parents=True,exist_ok=False)
    env=os.environ.copy();env.update(WINGROVE_DATA_ROOT=str(inputs),WINGROVE_WORK_ROOT=str(work),PYTHONDONTWRITEBYTECODE='1')
    subprocess.run([sys.executable,str(ROOT/'src/redraw_figures.py')],env=env,cwd=work,check=True)
    if len(list((work/'figures').glob('*.pdf')))!=16:raise ValueError('Expected sixteen figure PDFs')
    print(f'Figure files and receipts remain private at {work}')
if __name__=='__main__':main()
