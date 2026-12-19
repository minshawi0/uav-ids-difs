import json, numpy as np, pandas as pd, hashlib, zipfile, glob, pathlib
from pathlib import Path
import sys, shutil
base=Path(sys.argv[1])
run=Path(sys.argv[2])
for filename in ['best.pt','stats.json','feature_names.json','label_classes.json']:
 shutil.copyfile(run/filename,filename)
stats=json.load(open('stats.json'))
for f in ('feature_names.json','label_classes.json','train_rows.npy','val_rows.npy','test_rows.npy'):
 assert hashlib.sha256((base/f).read_bytes()).hexdigest()==stats['sha256'][f],f
for split in ('train','val'):
 d=pd.read_parquet(base/(split+'.parquet'))
 d['source_row']=np.load(base/(split+'_rows.npy'))
 assert len(d)==stats['rows_saved'][split]
 if split=='train':d=pd.concat([g.sample(min(512,len(g)),random_state=42) for _,g in d.groupby('label')])
 d.to_parquet(split+'.parquet',index=False)
with zipfile.ZipFile('AP-DIFS-inputs.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['train.parquet','val.parquet','best.pt','feature_names.json','label_classes.json','stats.json']:z.write(f)
