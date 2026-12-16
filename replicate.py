"""Offline, deterministic regeneration. No network and no non-standard imports."""
import argparse,sys
from pathlib import Path
if not __debug__:raise RuntimeError('Run without -O to enable all consistency checks.')
sys.dont_write_bytecode=True
from model import ROOT,export
from panel import panel
from adjust import adjusted
from levels import levels
from diagnostics import diagnostics
from locations import rosters
from robustness import robust
from buffalo import buffalo,examples
from validate import verify
from exhibits import make

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,help='Optional empty directory for a copy of regenerated exhibits.')
    parser.add_argument('--rebuild',action='store_true',help='Recompute without reading supplied results. Requires --output.')
    opt=parser.parse_args()
    if opt.rebuild and not opt.output:parser.error('Provide --output for --rebuild')
    data={}
    for fn in [panel,adjusted,levels,diagnostics,rosters,robust,buffalo,examples]:
        part=fn()
        assert not set(part).intersection(data)
        data.update(part)
    print(verify(data))
    files={Path('results')/k:export(k,rows)for k,rows in data.items()}
    files[Path('exhibits.tex')]=make(data)
    if not opt.rebuild:
        assert len(data)==len(list((ROOT/'results').glob('*.csv')))==17
        for p,raw in files.items():
            if (ROOT/p).read_bytes()!=raw:raise ValueError('Different contents in '+str(p))
        print('All 17 result files and the LaTeX exhibits match byte for byte.')
    if opt.output:
        dst=opt.output
        if dst.exists() and any(dst.iterdir()):raise FileExistsError('Choose an empty output directory.')
        (dst/'results').mkdir(parents=True)
        for p,raw in files.items():(dst/p).write_bytes(raw)
        print('Wrote 17 result files and the LaTeX exhibits.')
if __name__=='__main__':main()
