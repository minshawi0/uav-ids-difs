"""Run after section 3 of GCS Round 2. No training. See investigation.md."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from torch import nn

def read(path):
    return json.loads(path.read_text())

def model(width, n):
    layers = []
    channels = 1
    for filters in (64, 128, 256):
        layers.extend(
            [
                nn.Conv1d(channels, filters, 3, padding=1),
                nn.ReLU(),
                nn.BatchNorm1d(filters),
                nn.MaxPool1d(2),
            ]
        )
        channels = filters
    return nn.Sequential(
        *layers,
        nn.Flatten(),
        nn.Linear(256 * (width // 8), 512),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(512, 256),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(256, n),
    )


@torch.no_grad()
def investigate(data, runs):
    torch.set_num_threads(min(4, torch.get_num_threads()))
    train=pd.read_parquet(data/'train.parquet')
    val=pd.read_parquet(data/'val.parquet')
    names=read(data/'label_classes.json')
    a,b=names.index('DoS'),names.index('De-authentication')
    freq=torch.bincount(torch.tensor(train.label.values,dtype=torch.long))
    weights=freq.float().reciprocal()
    x=torch.from_numpy(val.drop(columns='label').to_numpy(copy=True))[:,None,:]
    y=torch.tensor(val.label.values,dtype=torch.long)
    for key,frame in [('train',train),('val',val),('test',pd.read_parquet(data/'test.parquet'))]:
        h=pd.util.hash_pandas_object(frame.drop(columns='label'),index=False)
        print(key,'DoS rows with identical De-authentication inputs:',int(h[frame.label==a].isin(h[frame.label==b]).sum()))
        restricted=frame.drop(columns=['label','field_02'])
        fingerprints=pd.util.hash_pandas_object(restricted,index=False)
        shared=fingerprints.isin(fingerprints[frame.label==b]) & (frame.label==a)
        print(key,'DoS rows matching De-authentication on 83 fields:',int(shared.sum()))
    print('relative weight' ,float(weights[b]/weights[a]))
    for n in (1,2):
        p=runs/f'round-{n}'
        assert np.array_equal(np.load(data/'train_rows.npy'),np.load(p/'train_rows.npy'))
        assert np.isin(np.load(data/'val_rows.npy'),np.load(p/'val_rows.npy')).all()
        assert hashlib.sha256((p/'best.pt').read_bytes()).hexdigest()==read(p/'checks.json')['checkpoint']
        net=model(x.shape[-1],len(names))
        net.load_state_dict(torch.load(p/'best.pt',map_location='cpu',weights_only=True))
        net.eval()
        logits=torch.cat([net(t) for t in x.split(512)])
        pred=logits.argmax(1)
        def loss(w):
            return round(nn.functional.cross_entropy(logits,y,weight=w).item(),5)
        print('round',n,'common validation rows',len(y),'accuracy',round((pred==y).float().mean().item(),5),
              'weighted loss',loss(weights),'ordinary loss',loss(None))
        for i,j in [(a,b),(b,a)]:
            print(names[i],int((y==i).sum()),'correct',int(((y==i)&(pred==i)).sum()),'called',names[j],int(((y==i)&(pred==j)).sum()))
        if n==2:
            test=pd.read_parquet(data/'test.parquet')
            tx=torch.from_numpy(test.drop(columns='label').to_numpy(copy=True))[:,None,:]
            tp=torch.cat([net(t) for t in tx.split(512)]).argmax(1).numpy()
            bad=(test.label.to_numpy()==a)&(tp==b)
            print('test DoS errors called De-authentication',int(bad.sum()),
                  'matching a test De-authentication example on 83 fields',int((bad&shared).sum()))
        h=pd.read_csv(p/'learning.csv')
        print('min loss epoch',int(h.loc[h.val_loss.idxmin(),'epoch']),'max accuracy epoch',int(h.loc[h.val_accuracy.idxmax(),'epoch']))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('data',type=Path)
    parser.add_argument('runs',type=Path)
    args=parser.parse_args()
    investigate(args.data,args.runs)
