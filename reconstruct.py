"""Regenerate and check every additional result for version 2."""
from pathlib import Path
import argparse,sys
if not __debug__:raise RuntimeError('Run without -O.')
sys.dont_write_bytecode=True
from screens import screens,blocks,frictions
from twins import generate
from crosscheck import regression
from walla import validation
from model import ROOT,group,link,encode

def outputs():
    rs,hist=group()
    baseline=screens(rs,hist)
    owners=link(rs,hist)
    data=dict(**baseline,frictions=frictions(rs,hist,owners),
              **generate(blocks(rs,hist,True),owners),
              witnesses=regression(rs,hist,owners),**validation())
    assert len(data)==13
    for name,rows in data.items():
        assert rows and all(list(r)==list(rows[0])for r in rows)
    return {name+'.csv':encode(rows,list(rows[0]))for name,rows in data.items()}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,help='Write to a new directory instead of comparing.')
    opt=parser.parse_args()
    files=outputs()
    if opt.output:
        opt.output.mkdir(parents=True,exist_ok=False)
        for name,raw in files.items():(opt.output/name).write_bytes(raw)
        print(f'Wrote {len(files)} files.')
    else:
        dst=ROOT/'extension'
        assert set(files)=={p.name for p in dst.iterdir()}
        for name,raw in files.items():assert raw==(dst/name).read_bytes(),name
        print(f'All {len(files)} additional files match exactly.')
if __name__=='__main__':main()
