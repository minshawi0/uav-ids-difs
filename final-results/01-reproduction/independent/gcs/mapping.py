"""Check GCS positions using reversible scaling. Column names remain provisional."""
import numpy as np
import pandas as pd
from pathlib import Path
import json,sys

def mapping(base,out):
    # Recover all raw numeric values needed for the checks from the saved training scaler.
    scales=json.loads((Path(__file__).parent/'gcs-scale.json').read_text())
    frame=pd.concat([pd.read_parquet(base/(k+'.parquet')) for k in ['train','val','test']])
    assert len(frame)==373891
    values={int(k):frame[f'field_{int(k):02d}'].values.astype(float)*std+mean for k,(mean,std) in scales.items()}
    rows=[]
    for i,j,k in [(10,11,12),(11,12,13),(32,37,42),(33,38,43)]:
        a,b,total=values[i],values[j],values[k]
        usable=(a>.01)&(b>.01)&(total>1)
        matches=usable & np.isclose(a+b,total,rtol=.0001,atol=.05)
        rows.append(dict(position_sum=f'{i}+{j}={k}',informative=int(usable.sum()),consistent=int(matches.sum())))
    pd.DataFrame(rows).to_csv(out,index=False)

if __name__=='__main__':mapping(Path(sys.argv[1]),Path(sys.argv[2]))
