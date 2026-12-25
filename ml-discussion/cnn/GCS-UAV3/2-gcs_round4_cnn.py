# GCS (UAV3-IDS), Round 4. Trial 42a is the selected model.
# Code copied unchanged from final-results/01-reproduction/03-gcs/round-4/GCS-Round-4.ipynb
# Each "# %%" block is one notebook cell. To run it, open that notebook in Colab with a GPU.

# %% [markdown]
# ## 1. Check the runtime
# Run this cell to confirm the device. Training starts only in section 4.

# %%
import torch
print("GCS Round 4 | 70% training | 10% validation | 20% testing")
print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU selected")

# %% [markdown]
# ## 2. Load the code
# Read the original workbook by position. The headers appear misaligned, so field names refer to positions. Preserve the raw label during deduplication. Use train-only category codes for address columns A and C, median imputation for missing numbers and standardization. Group equal inputs before splitting and check again after float32 conversion.

# %%
"""Part 1 clean baseline. Run with the verified ZIP or an existing processed directory."""

import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch import nn

PAPER = {"gcs": (74779, .94, .62)}
PRESETS = {"table8": (20, 2048, 5), "check": (1, 2048, 5), "previous": (1, 512, 10)}


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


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


def verify(path, key, keep):
    s = read(path / "stats.json")
    if (s["key"], s["schema"], s["split"], s["keep_ids"], s["overlap"]["same_xy"]) != (
        key,
        2,
        "random",
        keep,
        0,
    ):
        raise ValueError("Unexpected scenario, split or overlap")
    for file, expected in s["sha256"].items():
        if sha(path / file) != expected:
            raise ValueError(f"Changed input {path / file}")
    names = read(path / "feature_names.json")
    classes = read(path / "label_classes.json")
    keys = set()
    data = []
    for split in ("train", "val", "test"):
        frame = pd.read_parquet(path / (split + ".parquet"))
        if (
            list(frame) != names + ["label"]
            or len(frame) != s["rows_saved"][split]
            or not np.isfinite(frame.values).all()
        ):
            raise ValueError(split)
        h = set(pd.util.hash_pandas_object(frame, index=False).tolist())
        if keys.intersection(h):
            raise ValueError("Identical feature-label pair crosses splits")
        keys.update(h)
        x = torch.from_numpy(frame[names].to_numpy(dtype=np.float32, copy=True))[:, None, :]
        y = torch.from_numpy(frame.label.to_numpy(copy=True)).long()
        if torch.bincount(y).tolist() != [s["support"][split][c] for c in classes]:
            raise ValueError("Incorrect class counts")
        data.append((x, y))
    return s, names, classes, data


@torch.no_grad()
def predict(net, x, device):
    net.eval()
    return torch.cat([net(b.to(device)).cpu() for b in x.split(512)])


RULES = {"A": "weighted_loss"}
PLAN = [("42a",42),("42b",42),("43",43),("44",44),("45",45)]

def track(net, out, best, epoch, metrics):
    for code, metric in RULES.items():
        score = metrics[metric]
        if not np.isfinite(score):
            raise ArithmeticError(metric)
        if code in best:
            old = best[code]["value"]
            if (score <= old if code == "C" else score >= old):
                continue
        folder = out / code
        folder.mkdir(exist_ok=True)
        torch.save(net.state_dict(), folder / "best.pt")
        best[code] = dict(epoch=epoch, metric=metric, value=score)

def compare(net, out, best, classes, data, device):
    rows = []
    for code in RULES:
        folder = out / code
        net.load_state_dict(torch.load(folder/"best.pt", map_location=device, weights_only=True))
        for split, (features, truth) in zip(("validation","test"), data):
            pred = predict(net, features, device).argmax(1).numpy()
            actual = truth.numpy()
            report = classification_report(actual, pred, target_names=classes, output_dict=True, zero_division=0)
            save(folder / (split+".json"), report)
            prefix = "validation_" if split=="validation" else ""
            pd.DataFrame([report[k] for k in classes],index=classes).to_csv(folder/(prefix+"classes.csv"),index_label="class")
            matrix = confusion_matrix(actual,pred,labels=range(len(classes)))
            pd.DataFrame(matrix,index=classes,columns=classes).to_csv(folder/(prefix+"confusion.csv"),index_label="actual")
            rows.append(dict(rule=code,metric=RULES[code],epoch=best[code]["epoch"],split=split,
                             rows=len(actual),accuracy=report["accuracy"],macro_f1=report["macro avg"]["f1-score"],
                             dos_recall=report["DoS"]["recall"],deauth_recall=report["De-authentication"]["recall"],
                             dos_as_deauth=int(matrix[classes.index("DoS"),classes.index("De-authentication")])))
    results = pd.DataFrame(rows)
    results.to_csv(out/"selection.csv",index=False)
    table = [["Paper (Table 11)",*PAPER["gcs"]],["Round 2",74779,0.6840289386057583,0.6448749887888691]]
    for row in results[results.split=="test"].itertuples():
        table.append([f"{row.rule} · {row.metric} (epoch {row.epoch})",row.rows,row.accuracy,row.macro_f1])
    table = pd.DataFrame(table,columns=["source","test_rows","accuracy","macro_f1"])
    table.to_csv(out/"comparison.csv",index=False)
    return table

def run(root, out, seed, key="gcs", profile="keep-ids", preset="table8"):
    if key not in PAPER or profile not in ("keep-ids", "audited"):
        raise ValueError("Only GCS is enabled")
    path = root / key
    if profile == "keep-ids":
        path = path / profile
    s, names, classes, data = verify(path, key, profile == "keep-ids")
    (x, y), (vx, vy), (tx, ty) = data
    epochs, batch, patience = PRESETS[preset]
    torch.set_num_threads(min(4, torch.get_num_threads()))
    torch.manual_seed(seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    out.mkdir(exist_ok=False, parents=True)
    config = {
        "scenario": key, "round": 4, "rules": RULES, "tie_break": "earliest epoch", "baseline": "A", "split_percent_target": [70,10,20],
        "profile": profile,
        "preset": preset,
        "epochs": epochs,
        "batch": batch,
        "patience": patience,
        "seed": seed, "split_seed": s["seed"],
        "gpu": torch.cuda.get_device_name(0) if device=="cuda" else None,
        "cuda": torch.version.cuda, "cudnn": torch.backends.cudnn.version(),
        "deterministic": torch.are_deterministic_algorithms_enabled(),
        "cudnn_deterministic": torch.backends.cudnn.deterministic,
        "cudnn_benchmark": torch.backends.cudnn.benchmark,
        "device": device,
        "torch": str(torch.__version__),
        "sklearn": sklearn.__version__,
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "manifest": sha(path / "stats.json"),
        "features": names,
        "classes": classes,
        "rows": s["rows_saved"],
        "learning_rate": 0.001,
        "dropout": 0.3,
        "scheduler_patience": 3,
    }
    save(out / "settings.json", config)
    print(key, profile, preset, device, len(names), "features", s["rows_saved"], flush=True)
    net = model(len(names), len(classes)).to(device)
    save(out/"initial.json",dict(weights_sha256=hashlib.sha256(b"".join(
        a.detach().cpu().numpy().tobytes() for a in net.state_dict().values())).hexdigest()))
    weights = torch.bincount(y).float().reciprocal()
    loss = nn.CrossEntropyLoss(weight=weights.to(device))
    opt = torch.optim.Adam(net.parameters(), lr=0.001)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, patience=3)
    best = {}
    history = []
    for epoch in range(1, epochs + 1):
        net.train()
        for idx in torch.randperm(len(x)).split(batch):
            opt.zero_grad()
            loss(net(x[idx].to(device)), y[idx].to(device)).backward()
            opt.step()
        logits = predict(net, vx, device)
        value = nn.functional.cross_entropy(logits, vy, weight=weights).item()
        metrics = dict(weighted_loss=value,
                       ordinary_loss=nn.functional.cross_entropy(logits,vy).item(),
                       accuracy=float((logits.argmax(1)==vy).double().mean()))
        history.append(dict(epoch=epoch,**metrics))
        pd.DataFrame(history).to_csv(out/"learning.csv",index=False)
        print(f"Epoch {epoch}/{epochs}  weighted loss {value:.5f}  ordinary loss {metrics['ordinary_loss']:.5f}  accuracy {metrics['accuracy']:.2%}",flush=True)
        scheduler.step(value)
        track(net,out,best,epoch,metrics)
        if epoch-best["A"]["epoch"]>=patience:
            break
    # Freeze the baseline checkpoint before running any test predictions.
    for code in RULES:
        best[code]["sha256"]=sha(out/code/"best.pt")
    save(out/"checkpoints.json",best)
    print("Selected epochs", {code:item["epoch"] for code,item in best.items()})
    table=compare(net,out,best,classes,[(vx,vy),(tx,ty)],device)
    save(out/"checks.json",dict(verified_inputs=True,completed_epochs=len(history),
        identical_x_across_splits=0,round2_partitions_match=True,selected=best,
        exact_reproduction_claimed=False))
    return table

TARGET={'Benign': 97, 'Reconnaissance': 14285, 'Bruteforce': 10161, 'Evil Twin': 59, 'MITM': 2472, 'Scanning': 44464, 'Fake Landing': 489, 'De-authentication': 1321, 'DoS': 206681, 'DDoS': 93862}
import zipfile,re,hashlib,xml.etree.ElementTree as ET
import numpy as np
def read_inputs(path):
    from collections import Counter
    def letters(i):
        return (chr(64+i//26) if i>=26 else '')+chr(65+i%26)
    columns=[letters(i).encode() for i in range(85)]
    table=np.full((373891,84),np.nan)
    seen=set()
    ids=[]; labels=[]; types=Counter()
    with zipfile.ZipFile(path) as z:
        strings=[''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        with z.open('xl/worksheets/sheet1.xml') as sheet:
            tail=b''
            while block:=sheet.read(4*1024*1024):
                rows=(tail+block).split(b'</row>')
                tail=rows.pop()
                for row in rows:
                    if not ids and b'CG1"' in row: continue
                    cells=re.findall(rb'<v>([^<]*)</v>',row)
                    if len(cells)!=85:
                        pairs=re.findall(rb'<c r="([A-Z]+)\d+"[^>]*><v>([^<]*)</v>',row)
                        assert len(pairs)==len(cells)
                        by_col=dict(pairs)
                        cells=[by_col.get(k,b'nan') for k in columns]
                    key=hashlib.sha256(b'|'.join(cells)).digest()
                    if key in seen: continue
                    seen.add(key)
                    types.update(re.findall(rb'<c r="([A-Z]+)\d+"[^>]*t="s">',row))
                    if re.search(rb'<c r="E\d+"[^>]*t="s">',row[:480]):
                        assert strings[int(cells[4])]=="-"
                        cells[4]=b"nan"
                    table[len(ids)]=cells[:-1]
                    ids.append(int(re.search(rb'<row r="(\d+)"',row)[1]))
                    labels.append(strings[int(cells[-1])].strip())
    print(types,Counter(labels),len(ids))
    assert len(ids)==len(table)
    return table,np.array(ids),np.array(labels),strings,types

from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from collections import Counter
import joblib

def prepare(work,book):
    raw,ids,labels,strings,types=read_inputs(book)
    assert dict(Counter(labels))==TARGET
    assert types==Counter({b'A':373891,b'C':373891,b'CG':373891,b'E':25})
    assert np.isnan(raw[:,4]).sum()==25
    path=work/'gcs'/'keep-ids'
    path.mkdir(parents=True,exist_ok=True)
    classes,y=np.unique(labels,return_inverse=True)
    names=[f'field_{i:02d}' for i in range(1,85)]
    # Preserve groups of identical input rows, including across different labels.
    def hashes(x):
        return pd.util.hash_pandas_object(pd.DataFrame(x),index=False).to_numpy()
    group=hashes(raw)
    _,first,inv=np.unique(group,return_index=True,return_inverse=True)
    tr,other=train_test_split(np.arange(len(first)),test_size=.30,random_state=42,stratify=y[first])
    va,te=train_test_split(other,test_size=.5,random_state=42,stratify=y[first[other]])
    part=np.zeros(len(first),dtype=int)
    part[va]=1
    part[te]=2
    part=part[inv.ravel()]
    # Start with the grouped split. If rounding creates a match, move the whole
    # group to the earliest partition and refit until no match crosses splits.
    for step in range(8):
        x=raw.copy()
        train=part==0
        codes={}
        for j in (0,2):
            known=sorted({strings[int(k)] for k in raw[train,j]})
            codes[names[j]]=known
            lookup={s:i for i,s in enumerate(known)}
            x[:,j]=np.array([lookup.get(s,-1) for s in strings])[raw[:,j].astype(int)]
        med=np.nanmedian(x[train],axis=0)
        idx=np.where(np.isnan(x))
        x[idx]=med[idx[1]]
        scaler=StandardScaler().fit(x[train])
        z=scaler.transform(x).astype('float32')
        z[z==0]=0
        h=hashes(z)
        new=pd.Series(part).groupby(h).transform('min').to_numpy()
        if np.array_equal(new,part):break
        part=new
    else:raise ValueError("Could not isolate partitions")
    import collections
    # Reproduce the original partitions before changing the holdout allocation.
    import io
    original={'train_rows.npy': '5312e6249bc06833f60f015e221a7897f3a40cbeda61751ddcb49d8a03510c05', 'val_rows.npy': '3aaf343808fd91abcd3acc58585e387e9c96870729ec599530b3c6f076604bb3', 'test_rows.npy': 'bc82bdfed60bff89ca2a5fb50424b0621427e04292088fa04e28148ff437151f'}
    for i,name in enumerate(('train','val','test')):
        buf=io.BytesIO()
        np.save(buf,ids[part==i])
        if hashlib.sha256(buf.getvalue()).hexdigest()!=original[name+'_rows.npy']:
            raise ValueError("Round 1 row assignments changed")
    # Table 11 test supports in sorted class order. Move whole input groups.
    target=dict(zip(['Benign','Bruteforce','DDoS','De-authentication','DoS','Evil Twin','Fake Landing','MITM','Reconnaissance','Scanning'],
                    [19,2032,18773,264,41337,12,98,494,2857,8893]))
    need=Counter(target)
    need.subtract(labels[part==2])
    rng=np.random.default_rng(42)
    v=np.flatnonzero(part==1)
    groups=pd.Series(v).groupby(h[v],sort=False)
    pairs=collections.defaultdict(list)
    singles=collections.defaultdict(list)
    for g in groups.indices.values():
        ix=v[g]
        if len(ix)==1:
            singles[labels[ix[0]]].append(ix[0])
        else:
            pairs[tuple(sorted(labels[ix]))].append(ix)
    # Sample about one third of repeated pairs, preserving the rare class quota.
    for key,items in sorted(pairs.items()):
        take=round(len(items)/3)
        if 'Evil Twin' in key:
            take=max(take,need['Evil Twin']-len(singles['Evil Twin']))
        for j in rng.permutation(len(items))[:take]:
            part[items[j]]=2
            need.subtract(key)
    for label,k in need.items():
        if not 0<=k<=len(singles[label]):
            raise ValueError("Unreachable group quota for "+label)
        part[rng.permutation(singles[label])[:k]]=2
    assert Counter(labels[part==2])==target
    print("Round 1 training rows unchanged. All 10 Table 11 test counts match.")
    support={};sizes={};seen=set()
    for i,name in enumerate(('train','val','test')):
        mask=part==i
        keys=set(h[mask])
        assert not keys.intersection(seen)
        seen.update(keys)
        frame=pd.DataFrame(z[mask],columns=names)
        frame['label']=y[mask]
        frame.to_parquet(path/(name+'.parquet'),index=False)
        np.save(path/(name+'_rows.npy'),ids[mask])
        support[name]=dict(Counter(labels[mask]))
        assert len(support[name])==10
        sizes[name]=len(frame)
    assert sum(sizes.values())==373891
    save(path/'label_classes.json',classes.tolist())
    save(path/'feature_names.json',names)
    save(path/'source_headers.json',dict(zip(names,strings[:84])))
    joblib.dump(dict(medians=med,categories=codes,unknown=-1,scaler=scaler,sklearn=sklearn.__version__),path/'preprocessor.joblib')
    save(path/'stats.json',dict(schema=2,key='gcs',split='random',seed=42,keep_ids=True,round=4,table11_support=target,
        rows_saved=sizes,support=support,source_sha256=sha(book),overlap=dict(same_xy=0,same_x=0),
        raw_rows=823632,unique_raw_labels=373891,distinct_input_groups=len(first),
        missing=dict(zip(names,np.isnan(raw).sum(axis=0).tolist())),row_numbering='Excel worksheet rows including header',
        sha256={f.name:sha(f) for f in path.iterdir() if f.name!='stats.json'}))
    verify(path,'gcs',True)
    expected_rows={'val_rows.npy': '663edc20a6828a15ade15e322b69b9b1e7730516646855cf92cce3254d1ae9e3', 'train_rows.npy': '5312e6249bc06833f60f015e221a7897f3a40cbeda61751ddcb49d8a03510c05', 'test_rows.npy': '17803388ae1e72b5f436296d112df53acd296865ed7ca8b722745d70f3d180d7'}
    if any(sha(path/name)!=expected for name,expected in expected_rows.items()):
        raise ValueError("Row assignments differ from Round 2")
    print("All three row assignments match GCS Round 2.")
    print('GCS verified' ,sizes,'| 84 inputs | 10 classes | No identical inputs across partitions')

def summarize(out):
    rows=[]
    for tag,seed in PLAN:
        folder=out/tag
        settings=read(folder/"settings.json")
        assert settings["seed"]==seed and settings["split_seed"]==42
        checkpoint=read(folder/"checkpoints.json")["A"]
        assert sha(folder/"A"/"best.pt")==checkpoint["sha256"]
        history=pd.read_csv(folder/"learning.csv",float_precision="round_trip")
        assert checkpoint["epoch"]==int(history.loc[history.weighted_loss.idxmin(),"epoch"])
        results=pd.read_csv(folder/"selection.csv").set_index("split")
        assert results.loc["test","rows"]==74779 and results.loc["validation","rows"]==37369
        rows.append(dict(run=tag,seed=seed,epoch=checkpoint["epoch"],epochs_run=len(history),
                         val_accuracy=results.loc["validation","accuracy"],
                         val_macro_f1=results.loc["validation","macro_f1"],
                         **results.loc["test",["accuracy","macro_f1","dos_recall","deauth_recall","dos_as_deauth"]].to_dict()))
    table=pd.DataFrame(rows).set_index("run")
    table.to_csv(out/"runs.csv")
    metrics=["accuracy","macro_f1","dos_recall","deauth_recall"]
    summary=table.loc[["43","44","45"],metrics].agg(["mean","std","min","max"])
    summary.loc["range"]=summary.loc["max"]-summary.loc["min"]
    summary.to_csv(out/"across_seeds.csv")
    repeat={k:abs(float(table.loc["42a",k])-float(table.loc["42b",k])) for k in metrics}
    for f in ["initial.json","learning.csv","A/best.pt","A/confusion.csv"]:
        repeat[f+"_identical"]=sha(out/"42a"/f)==sha(out/"42b"/f)
    save(out/"repeat_42.json",repeat)
    print("Seed 42 absolute gaps in percentage points", {k:round(100*repeat[k],3) for k in metrics})
    print("Same initial weights:",repeat["initial.json_identical"],"| Same saved checkpoint bytes:",repeat["A/best.pt_identical"])
    return table,summary

# %% [markdown]
# ## 3. Verify the Round 2 partitions
# Reuse the verified workbook if available in this runtime, otherwise fetch it from Figshare. If the download fails, select the supplied GCS-Round-4-inputs.zip. It contains the same prepared partitions without a pickle file. Only a file matching the recorded digest is accepted.

# %%
from urllib.request import urlopen, Request
import tempfile, zipfile, shutil, hashlib
from pathlib import Path
work=Path(tempfile.mkdtemp(prefix="gcs-check-"))
archive=work/"UAV-NIDD-UAG.zip"
book=work/"GCS.xlsx"

def restore(zfile):
    if sha(zfile)!="8feb79656d819bcf7713926580dda2860a13edf797800ef8fafa4df954134313":
        raise ValueError("Select the unchanged GCS-Round-4-inputs.zip")
    path=work/"gcs"/"keep-ids"
    path.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(zfile) as z:
        for member in z.namelist():
            assert Path(member).name==member and Path(member).suffix in (".json",".npy",".parquet")
            (path/member).write_bytes(z.read(member))
    stats=read(path/"stats.json")
    stats["round"]=4
    stats["sha256"].pop("preprocessor.joblib",None)
    stats["frozen_inputs"]=sha(zfile)
    save(path/"stats.json",stats)
    verify(path,"gcs",True)
    print("Verified frozen Round 2 partitions",stats["rows_saved"])

def download():
    url="https://ndownloader.figshare.com/files/48745870"
    size=1825769456
    with archive.open("wb") as f:
        f.truncate(size)
        for start,end in [(size-65556,size-1),(1614965312,1791898720)]:
            with urlopen(Request(url,headers={"Range":f"bytes={start}-{end}"}),timeout=180) as r:
                if r.status==200:
                    f.seek(0)
                    shutil.copyfileobj(r,f)
                    assert f.tell()==size
                    break
                if r.headers.get("Content-Range")!=f"bytes {start}-{end}/{size}":
                    raise ValueError("Figshare archive changed. Check version.")
                f.seek(start)
                shutil.copyfileobj(r,f)
                assert f.tell()==end+1
    with zipfile.ZipFile(archive) as z, z.open("UAV-NIDD-UAG/UAV-NIDD/UAV-NDD CSV/GSC Case3 Label .csv") as src, book.open("wb") as dst:
        shutil.copyfileobj(src,dst)
    archive.unlink()

backup=Path("GCS-Round-4-inputs.zip")
root=work
if not backup.exists():
    candidates=[Path("GCS.xlsx"),*Path(tempfile.gettempdir()).glob("gcs-check-*/GCS.xlsx")]
    cached=next((f for f in candidates if f.is_file() and sha(f)=="0e5d6bc2043d262ec952db8159cb2ba5676576d1f23ef7ede3b163d1c327904d"),None)
    if cached:
        book=cached
    else:
        try:
            download()
        except (OSError,ValueError,AssertionError,zipfile.BadZipFile,KeyError) as err:
            print("Figshare unavailable. Select GCS-Round-4-inputs.zip",type(err).__name__)
            from google.colab import files
            uploaded=files.upload()
            if len(uploaded)!=1: raise ValueError("Select one ZIP")
            backup=work/"inputs.zip"
            backup.write_bytes(next(iter(uploaded.values())))
if backup.exists():
    restore(backup)
else:
    with book.open("rb") as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()=='0e5d6bc2043d262ec952db8159cb2ba5676576d1f23ef7ede3b163d1c327904d'
    print("GCS workbook verified.")

    prepare(root,book)

# %% [markdown]
# ## 4. Run the five trials
# Run once. Each trial starts from scratch and can take up to 20 epochs with patience 5. Only training randomness varies. Each trial saves its own model and validation and test reports. If interrupted, rerun this cell in the same session to reuse completed trials.

# %%
if not torch.cuda.is_available():
    raise RuntimeError("Select a GPU runtime and rerun sections 1 through 3.")
import uuid
out=root/"gcs-round4-stability"
out.mkdir(exist_ok=True)
for tag,seed in PLAN:
    dest=out/tag
    if dest.exists():
        print("Already completed",tag)
        continue
    print("Starting trial",tag,"with training seed",seed,flush=True)
    tmp=root/("trial-"+uuid.uuid4().hex)
    run(root,tmp,seed)
    tmp.rename(dest)
table,summary=summarize(out)
fmt={k:"{:.2%}" for k in ["accuracy","macro_f1","dos_recall","deauth_recall","val_accuracy","val_macro_f1"]}
display(table.style.format(fmt))
print("Seeds 43–45 only · sample standard deviation and range are in percentage points")
display(summary.style.format("{:.2%}"))

# %% [markdown]
# ## 5. Download results
# Save the ZIP containing all five checkpoints, their metrics and histories, the row files, preprocessing state, stability summary and chart.

# %%
import matplotlib.pyplot as plt
from IPython.display import Image, display
from pathlib import Path
import sys
path = root / "gcs" / "keep-ids"
for item in path.iterdir():
    if item.suffix != ".parquet":
        shutil.copy2(item, out / item.name)
fig,ax=plt.subplots(1,2,figsize=(13,4.5),layout="constrained")
for tag,seed in PLAN:
    h=pd.read_csv(out/tag/"learning.csv")
    ax[0].plot(h.epoch,h.weighted_loss,marker=".",label=tag)
ax[0].legend(ncol=2)
ax[0].set(xlabel="Epoch",ylabel="Weighted validation loss",title="GCS Round 4")
table[["accuracy","macro_f1"]].plot.bar(ax=ax[1],rot=0,color=["#155477","#d88835"])
ax[1].set(ylim=(0,1),xlabel="Training trial",title="Test scores on the same 74,779 rows")
ax[1].legend(loc="lower right")
fig.savefig(out/"comparison.png",dpi=130)
plt.close(fig)
display(Image(filename=str(out/"comparison.png")))
result=shutil.make_archive(str(Path.cwd()/(out.name+"-"+uuid.uuid4().hex[:8])),"zip",out)
print("Saved",result)
if "google.colab" in sys.modules:
    from google.colab import files
    files.download(result)
