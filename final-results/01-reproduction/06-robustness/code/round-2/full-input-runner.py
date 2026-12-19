"""Resumable offline defensive evaluation of fixed standardized tensor cohorts.

No raw traffic, modified inputs or feature-specific perturbation constraints exported.
Run only on authorized cohorts. Full-input independent protocol; not a paper-exact reproduction.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import time, os
import torch as _t
DEVTYPE = "gpu" if _t.cuda.is_available() else "cpu"
EPS = float(os.environ.get("UAV_IDS_EPS", "0.1")); STEP = float(os.environ.get("UAV_IDS_STEP", "0.01")); ITERS = int(os.environ.get("UAV_IDS_ITERS", "10")); SEED = int(os.environ.get("UAV_IDS_SEED", "42")); MAXEP = int(os.environ.get("UAV_IDS_MAX_EPOCHS", "20"))

import art
import numpy as np
import pandas as pd
import torch
from art.attacks.evasion import FastGradientMethod, BasicIterativeMethod
from art.estimators.classification import PyTorchClassifier

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def atomic_json(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)

def atomic_save(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    torch.save(obj, tmp)
    tmp.replace(path)

def fixed_json(path, value):
    if path.exists():
        if json.loads(path.read_text()) != value:
            raise ValueError(f"Configuration changed: {path}")
    else:
        atomic_json(path, value)

def load_architecture(bundle):
    spec = importlib.util.spec_from_file_location("trusted_model_defs", bundle / "model_defs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.model

def load_net(factory, m, file, device):
    net = factory(m["width"], m["classes"]).to(device)
    net.load_state_dict(torch.load(file, map_location=device, weights_only=True))
    return net.eval()

def classifier(net, m):
    return PyTorchClassifier(model=net, loss=torch.nn.CrossEntropyLoss(),
        input_shape=(1,m["width"]), nb_classes=m["classes"], device_type=DEVTYPE)

def attack_for(net,m,family):
    c=classifier(net,m)
    if family == "FGSM":
        return FastGradientMethod(estimator=c,norm=np.inf,eps=EPS,targeted=False,batch_size=128)
    return BasicIterativeMethod(estimator=c,eps=EPS,eps_step=STEP,max_iter=ITERS,
        targeted=False,batch_size=128,verbose=False)

def check_arrays(x,y,n,m):
    if x.shape != (n,m["width"]) or y.shape != (n,):
        raise ValueError("Unexpected cohort shape")
    if not np.isfinite(x).all() or not np.issubdtype(y.dtype,np.integer) or y.min()<0 or y.max()>=m["classes"]:
        raise ValueError("Invalid cohort values")
    return x.astype(np.float32)[:,None,:], y.astype(np.int64)

def augmented_chunks(x,y,atk,m,stage):
    for start in range(0,len(y),4096):
        end=min(start+4096,len(y))
        chunk=atk.generate(x=x[start:end],y=np.eye(m["classes"],dtype=np.float32)[y[start:end]])
        if chunk.shape!=x[start:end].shape or not np.isfinite(chunk).all():
            raise ArithmeticError("Invalid defensive tensor-space batch")
        yield start,end,chunk
        if end==len(y) or end%32768==0:
            print(f"{stage}: {end}/{len(y)}",flush=True)

def train(bundle,out,m,factory,family,device,common):
    out.mkdir(parents=True,exist_ok=True)
    config=dict(common,phase="defensive-training",family=family,seed=SEED,epsilon=EPS,
        bim_step=STEP,bim_iterations=ITERS,label_policy="true",augmentation="static equal clean/augmented training rows",
        train_batch=2048,eval_batch=128,max_epochs=MAXEP,patience=5,learning_rate=0.001,
        selection="minimum weighted clean validation loss",test_used_in_training=False)
    fixed_json(out/"settings.json",config)
    done=out/"train-complete.json"; best_path=out/"best.pt"
    if done.exists():
        status=json.loads(done.read_text())
        if digest(best_path)!=status["best_sha256"]: raise ValueError("Completed checkpoint hash mismatch")
        print(f"SKIP verified completed training: {family}",flush=True)
        return best_path
    torch.manual_seed(SEED); np.random.seed(SEED)
    # Test cohort is not loaded or accessed in this function.
    with np.load(bundle/"training-cohorts.npz",allow_pickle=False) as d:
        x,y=check_arrays(d["train_x"],d["train_y"],m["train_rows"],m)
        vx,vy=check_arrays(d["val_x"],d["val_y"],m["val_rows"],m)
    if len(np.unique(y))!=m["classes"]: raise ValueError("Missing training class")
    initial=load_net(factory,m,bundle/"original-best.pt",device)
    atk=attack_for(initial,m,family); aug=np.empty_like(x)
    for a,b,chunk in augmented_chunks(x,y,atk,m,f"{family} training augmentation"):
        aug[a:b]=chunk
    del atk,initial,chunk
    aug_sha=hashlib.sha256(aug.tobytes(order="C")).hexdigest()
    tx=torch.from_numpy(np.concatenate([x,aug])); ty=torch.from_numpy(np.tile(y,2))
    del aug,x,y
    vx=torch.from_numpy(vx); vy=torch.from_numpy(vy).to(device)
    net=load_net(factory,m,bundle/"original-best.pt",device)
    weights=torch.bincount(ty,minlength=m["classes"]).float().reciprocal().to(device)
    criterion=torch.nn.CrossEntropyLoss(weight=weights)
    opt=torch.optim.Adam(net.parameters(),lr=0.001)
    sched=torch.optim.lr_scheduler.ReduceLROnPlateau(opt,patience=3)
    history=[]; best=float("inf"); best_epoch=0; best_model=None; start=1
    last=out/"last.pt"
    if last.exists():
        p=torch.load(last,map_location="cpu",weights_only=True)
        if p["augmentation_sha256"]!=aug_sha:
            raise ValueError("Regenerated augmentation differs; preserve old checkpoint and start a separate run")
        net.load_state_dict(p["model"]); opt.load_state_dict(p["optimizer"]); sched.load_state_dict(p["scheduler"])
        history=p["history"]; best=p["best"]; best_epoch=p["best_epoch"]; best_model=p["best_model"]
        torch.set_rng_state(p["cpu_rng"])
        start=p["epoch"]+1
        atomic_save(best_path,best_model)
        print(f"Resuming {family} at epoch {start}",flush=True)
    for epoch in range(start,MAXEP+1):
        if epoch-1-best_epoch>=5 and best_epoch: break
        tick=time.monotonic()
        net.train()
        for idx in torch.randperm(len(ty)).split(2048):
            opt.zero_grad(set_to_none=True)
            loss=criterion(net(tx[idx].to(device)),ty[idx].to(device))
            if not torch.isfinite(loss): raise ArithmeticError("Nonfinite training loss")
            loss.backward(); opt.step()
        net.eval()
        with torch.no_grad():
            logits=torch.cat([net(b.to(device)) for b in vx.split(128)])
            value=float(criterion(logits,vy))
            acc=float((logits.argmax(1)==vy).float().mean())
        if not np.isfinite(value): raise ArithmeticError("Nonfinite validation loss")
        sched.step(value)
        history.append(dict(epoch=epoch,validation_loss=value,validation_accuracy=acc,
            learning_rate=opt.param_groups[0]["lr"],seconds=time.monotonic()-tick))
        if value<best:
            best=value; best_epoch=epoch
            best_model={k:v.detach().cpu().clone() for k,v in net.state_dict().items()}
        # Single resumable source of truth, then regenerate the derivative files.
        atomic_save(last,dict(epoch=epoch,model=net.state_dict(),optimizer=opt.state_dict(),
            scheduler=sched.state_dict(),history=history,best=best,best_epoch=best_epoch,
            best_model=best_model,augmentation_sha256=aug_sha,cpu_rng=torch.get_rng_state(),
            cuda_rng=(torch.cuda.get_rng_state(device) if torch.cuda.is_available() else torch.empty(0,dtype=torch.uint8))))
        atomic_save(best_path,best_model)
        pd.DataFrame(history).to_csv(out/"history.csv",index=False)
        print(f"{family} epoch {epoch}/{MAXEP} | val loss {value:.6f} | accuracy {acc:.4%} | best {best_epoch}",flush=True)
        if epoch-best_epoch>=5: break
    if best_model is None: raise ValueError("No completed training epoch")
    pd.DataFrame(history).to_csv(out/"history.csv",index=False)
    atomic_json(done,dict(best_epoch=best_epoch,best_validation_loss=best,epochs=len(history),
        best_sha256=digest(best_path),completed=True))
    return best_path

@torch.no_grad()
def predict(net,x,device):
    net.eval()
    return np.concatenate([net(b.to(device)).argmax(1).cpu().numpy() for b in torch.from_numpy(x).split(128)])

def evaluate(out,m,factory,test_path,model_path,family,state,device,common):
    out.mkdir(parents=True,exist_ok=True)
    cfg=dict(common,phase="held-out-evaluation",family=family,state=state,model_sha256=digest(model_path),
        test_sha256=digest(test_path),epsilon=EPS,bim_step=STEP,bim_iterations=ITERS,label_policy="true",eval_batch=128)
    fixed_json(out/"settings.json",cfg)
    summary_path=out/"summary.json"; csv_path=out/"paired.csv"
    if summary_path.exists():
        s=json.loads(summary_path.read_text())
        if digest(csv_path)!=s["paired_sha256"]:raise ValueError("Paired CSV hash mismatch")
        print(f"SKIP verified completed evaluation: {family} {state}",flush=True)
        return s
    tick=time.monotonic()
    with np.load(test_path,allow_pickle=False) as d:
        x,y=check_arrays(d["x"],d["y"],m["test_rows"],m)
        ids=d["sample_id"]
    if ids.shape!=(len(y),) or not np.issubdtype(ids.dtype,np.integer) or len(np.unique(ids))!=len(ids):
        raise ValueError("Invalid test IDs")
    net=load_net(factory,m,model_path,device)
    clean=predict(net,x,device)==y
    if state=="Initial" and "initial_clean_correct" in m and int(clean.sum())!=m["initial_clean_correct"]:
        raise ValueError("Frozen-model baseline count mismatch")
    atk=attack_for(net,m,family); evaluated=np.zeros(len(y),dtype=bool)
    for a,b,chunk in augmented_chunks(x,y,atk,m,f"{family} {state} evaluation"):
        evaluated[a:b]=predict(net,chunk,device)==y[a:b]
    del atk,chunk
    c=int(clean.sum()); lost=int((clean & ~evaluated).sum())
    if c==0:raise ValueError("Undefined conditional score")
    pd.DataFrame(dict(sample_id=ids,clean_correct=clean.astype(int),evaluated_correct=evaluated.astype(int))).to_csv(csv_path,index=False)
    s=dict(scenario=m["scenario"],family=family,method="all",state=state,paired_n=len(y),
        clean_correct=c,new_errors=lost,clean_pct=100*c/len(y),conditional_robust_pct=100*(c-lost)/c,
        asr_pct=100*lost/c,unconditional_pct=100*evaluated.mean(),seconds=time.monotonic()-tick,
        paired_sha256=digest(csv_path))
    atomic_json(summary_path,s);print(json.dumps(s,indent=2),flush=True)
    return s

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle",type=Path,required=True);p.add_argument("--test",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--families",nargs="+",choices=["FGSM","BIM"],default=["FGSM","BIM"])
    p.add_argument("--skip-initial",action="store_true",help="Only for already evaluated baselines")
    p.add_argument("--initial-only",action="store_true",help="Evaluate the frozen initial model only")
    p.add_argument("--dry-run",action="store_true",help="Verify paths and pinned hashes without training")
    a=p.parse_args(); m=json.loads(a.manifest.read_text())
    if m["scenario"] not in {"AP","UAV","GCS"}:raise ValueError("Unexpected scenario")
    if any(not isinstance(m[k],int) or m[k]<=0 for k in ["width","classes","train_rows","val_rows","test_rows"]):
        raise ValueError("Positive cohort dimensions required")
    for path,key in [(a.bundle/"training-cohorts.npz","training_sha256"),(a.bundle/"original-best.pt","model_sha256"),
                     (a.test,"test_sha256")]:
        if digest(path)!=m[key]: raise ValueError(f"SHA mismatch: {path}")
    defs=a.bundle/"model_defs.py"
    if not defs.is_file():raise FileNotFoundError(defs)
    if a.dry_run:
        print("Input SHA-256 checks passed. No training or evaluation performed.");return
    if art.__version__!="1.20.1":raise ValueError("Use ART 1.20.1")
    torch.set_num_threads(os.cpu_count() or 4);torch.set_num_interop_threads(1)
    device=torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    common=dict(scenario=m["scenario"],protocol="independent offline standardized full-input tensor-space",
         art=art.__version__,torch=str(torch.__version__),gpu=(torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"),
         original_model_sha256=m["model_sha256"],training_sha256=m["training_sha256"],model_defs_sha256=digest(defs),
         manifest=m)
    model_factory=load_architecture(a.bundle)
    a.out.mkdir(parents=True,exist_ok=True)
    fixed_json(a.out/"manifest.json",m); all_scores=[]
    for family in dict.fromkeys(a.families):
        base=a.out/family.lower()
        if not a.skip_initial:
            all_scores.append(evaluate(base/"initial",m,model_factory,a.test,a.bundle/"original-best.pt",family,"Initial",device,common))
        if a.initial_only:
            pd.DataFrame(all_scores).to_csv(a.out/"summary.csv",index=False); continue
        checkpoint=train(a.bundle,base/"training",m,model_factory,family,device,common)
        all_scores.append(evaluate(base/"retrained",m,model_factory,a.test,checkpoint,family,"Retrained",device,common))
        pd.DataFrame(all_scores).to_csv(a.out/"summary.csv",index=False)
    print("QUEUE COMPLETE:",a.out,flush=True)
if __name__=="__main__":main()
