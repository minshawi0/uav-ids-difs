"""Prepare private UAV/GCS standardized cohorts from selected historical splits.
No training or perturbation generation. Fail closed on row and clean baseline mismatch.
"""
import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import torch

CASES={
 "UAV":dict(ref="02-uav/round-2",notebook="UAV-Round-2.ipynb",checkpoint="best.pt",
            rows=(594339,83713,169513),width=44,classes=13,correct=163213),
 "GCS":dict(ref="03-gcs/round-4",notebook="GCS-Round-4.ipynb",checkpoint="42a/A/best.pt",
            rows=(261743,37369,74779),width=84,classes=10,correct=67550),
}
GCS_ZIP_SHA="8feb79656d819bcf7713926580dda2860a13edf797800ef8fafa4df954134313"
def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(path):return json.loads(path.read_text())
def write(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n")
def definitions(repo,case):
    spec=CASES[case]; nb=read(repo/"part1"/spec["notebook"])
    code="".join(nb["cells"][4]["source"])
    if case=="UAV":
        # Compatibility only: avoid empty assignment with newer pandas and use float
        # values in the already float-valued numeric parser.
        old='        n.loc[hexes.index] = hexes.map({v: int(v, 16) for v in hexes.unique()})'
        new='        if len(hexes):\n            n.loc[hexes.index] = hexes.map({v: int(v, 16) for v in hexes.unique()}).astype(float)'
        if old not in code:raise ValueError("UAV parser source differs from inspected notebook")
        code=code.replace(old,new)
        old='        n.loc[units.index] = units.astype(float)'
        if old not in code:raise ValueError("UAV unit parser source differs")
        code=code.replace(old,'        if len(units):\n            n.loc[units.index] = units.astype(float)')
    ns={"__name__":"cohort_definitions"}
    exec(compile(code,spec["notebook"],"exec"),ns)
    return code,ns
def prepared(work,case,ns,gcs_zip):
    if case=="GCS":
        if sha(gcs_zip)!=GCS_ZIP_SHA:raise ValueError("Frozen GCS archive SHA256 mismatch")
        path=work/"gcs";path.mkdir()
        with zipfile.ZipFile(gcs_zip) as z:
            if z.testzip() is not None:raise ValueError("GCS archive corrupt")
            for name in z.namelist():
                if Path(name).name!=name or Path(name).suffix not in {".json",".npy",".parquet"}:
                    raise ValueError("Unexpected frozen archive member")
                (path/name).write_bytes(z.read(name))
        return path
    result=ns["prepare_uav"](work)
    return result/"uav"/"keep-ids"
def package(repo,home,case,gcs_zip):
    spec=CASES[case]; ref=repo/"final-results/01-reproduction"/spec["ref"]
    frozen=read(ref/"stats.json")
    clean_ref=read(repo/"final-results/01-reproduction/independent/robustness"/f"{case}-clean.json")
    out=home/"kaggle-packages"/case
    manifest_path=out/"manifest.json"
    if manifest_path.is_file():
        m=read(manifest_path)
        for name,key in [("training-cohorts.npz","training_sha256"),("test-cohort.npz","test_sha256"),("original-best.pt","model_sha256")]:
            if sha(out/name)!=m[key]:raise ValueError(f"Existing package hash mismatch: {out/name}")
        print("SKIP verified package:",out,flush=True);return
    out.mkdir(parents=True,exist_ok=True)
    work=Path(tempfile.mkdtemp(prefix=f"{case.lower()}-selected-",dir=home))
    code,ns=definitions(repo,case)
    path=prepared(work,case,ns,gcs_zip)
    names=read(ref/"feature_names.json"); classes=read(ref/"label_classes.json")
    if names!=read(path/"feature_names.json") or classes!=read(path/"label_classes.json"):
        raise ValueError("Feature/class order differs")
    if len(names)!=spec["width"] or len(classes)!=spec["classes"]:raise ValueError("Unexpected architecture dimensions")
    arrays={}; used=set(); parquet_matches={}; archive_parquet_matches={}
    archive_stats=read(path/"stats.json") if case=="GCS" else None
    if archive_stats is not None:
        if archive_stats["rows_saved"]!=frozen["rows_saved"] or archive_stats["key"]!="gcs":
            raise ValueError("Frozen GCS archive partition metadata differs")
    for split,n in zip(["train","val","test"],spec["rows"]):
        rows_path=path/f"{split}_rows.npy"
        if sha(rows_path)!=frozen["sha256"][rows_path.name]:raise ValueError(f"Frozen {case} {split} row assignments differ")
        ids=np.load(rows_path,allow_pickle=False)
        if ids.shape!=(n,) or len(np.unique(ids))!=n or used.intersection(ids.tolist()):raise ValueError("Rows overlap or duplicate")
        used.update(ids.tolist())
        parquet=path/f"{split}.parquet"; parquet_matches[split]=sha(parquet)==frozen["sha256"][parquet.name]
        if archive_stats is not None:
            archive_parquet_matches[split]=sha(parquet)==archive_stats["sha256"][parquet.name]
            if not archive_parquet_matches[split]:
                raise ValueError("GCS archive internal parquet digest mismatch")
        frame=pd.read_parquet(parquet)
        if list(frame)!=names+["label"] or len(frame)!=n:raise ValueError("Partition schema mismatch")
        x=frame[names].to_numpy(dtype=np.float32,copy=True); y=frame.label.to_numpy(copy=True).astype(np.int64)
        if not np.isfinite(x).all() or y.min()<0 or y.max()>=len(classes):raise ValueError("Invalid model tensors")
        counts=np.bincount(y,minlength=len(classes))
        if counts.tolist()!=[frozen["support"][split][c] for c in classes]:raise ValueError("Class supports changed")
        arrays[split]=(x,y,ids); del frame
        print(case,split,x.shape,"row IDs verified; parquet byte hash match:",parquet_matches[split],flush=True)
    model_file=ref/spec["checkpoint"]
    if sha(model_file)!=clean_ref["model_id"]:raise ValueError("Original checkpoint changed")
    net=ns["model"](len(names),len(classes))
    net.load_state_dict(torch.load(model_file,map_location="cpu",weights_only=True));net.eval()
    tx,ty,tids=arrays["test"]
    with torch.no_grad():
        flags=np.concatenate([net(b).argmax(1).numpy()==ty[i:i+len(b)] for i,b in
              ((i,torch.from_numpy(tx[i:i+128])[:,None,:]) for i in range(0,len(ty),128))])
    digest=hashlib.sha256(("sample_id,clean_correct\n"+"".join(f"{i},{int(v)}\n" for i,v in zip(tids,flags))).encode()).hexdigest()
    if int(flags.sum())!=spec["correct"] or digest!=clean_ref["records_sha256"]:
        raise ValueError(f"{case} original clean flag digest mismatch: {int(flags.sum())}, {digest}")
    print(case,"frozen clean flags verified:",int(flags.sum()),"/",len(flags),flush=True)
    train_x,train_y,train_ids=arrays["train"]; val_x,val_y,val_ids=arrays["val"]
    np.savez_compressed(out/"training-cohorts.npz",train_x=train_x,train_y=train_y,val_x=val_x,val_y=val_y,
                       train_ids=train_ids,val_ids=val_ids)
    np.savez_compressed(out/"test-cohort.npz",x=tx,y=ty,sample_id=tids)
    shutil.copy2(model_file,out/"original-best.pt")
    (out/"model_defs.py").write_text(code)
    m=dict(scenario=case,width=len(names),classes=len(classes),train_rows=len(train_y),val_rows=len(val_y),
         test_rows=len(ty),initial_clean_correct=int(flags.sum()),training_sha256=sha(out/"training-cohorts.npz"),
         model_sha256=sha(out/"original-best.pt"),test_sha256=sha(out/"test-cohort.npz"))
    write(out/"preparation-provenance.json",dict(source="verified original notebook and frozen row assignments",
         parquet_byte_hash_matches=parquet_matches,archive_parquet_hash_matches=archive_parquet_matches,clean_records_sha256=digest,preparation_directory=str(work),
         parser_compatibility_adjustment=(case=="UAV")))
    write(manifest_path,m)
    print("PACKAGE COMPLETE:",out,flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,required=True);p.add_argument("--home",type=Path,required=True)
    p.add_argument("--cases",nargs="+",choices=CASES,default=["GCS","UAV"])
    p.add_argument("--gcs-zip",type=Path,required=True)
    a=p.parse_args(); a.home.mkdir(parents=True,exist_ok=True)
    torch.set_num_threads(4)
    for case in dict.fromkeys(a.cases):package(a.repo,a.home,case,a.gcs_zip)
if __name__=="__main__":main()
