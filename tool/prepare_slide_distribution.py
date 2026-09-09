"""Prepare a binned empirical bootstrap distribution for the academic slides."""
from pathlib import Path
import json
import numpy as np
root=Path(__file__).resolve().parents[1]
draws=np.load(root/'results/bootstrap_J_R5.npy')
edges=np.arange(0,70,2)
counts,_=np.histogram(draws,bins=edges)
assert len(draws)==9999 and counts.sum()==len(draws)
out=root/'.build/academic'
out.mkdir(parents=True,exist_ok=True)
(out/'distribution.json').write_text(json.dumps({
    'centers':((edges[:-1]+edges[1:])/2).tolist(),
    'density':(counts/len(draws)/2).tolist(),
    'count':len(draws),'bin_width':2,'range':[0,68]
}),encoding='utf8')
