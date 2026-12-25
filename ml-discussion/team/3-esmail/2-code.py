"""Esmail: the code you explain.

Parts copied from the project so you can study and show them. This file is not meant to be run on its own.
The full files are named above each part.
"""


# ======================================================================
# 1. AP: the new split of Round 2
# From: ml-discussion/cnn/AP-UAV2/2-ap_round2_cnn.py, lines 474-479
# ======================================================================
pool,test=train_test_split(y.index.to_numpy(),test_size=.20,stratify=y,random_state=42)
train,val=train_test_split(pool,test_size=63124,stratify=y.loc[pool],random_state=42)
train,val,test=map(np.sort,(train,val,test))
target=[34502,6318,31098,4722,2007,4917,1003,25908,4,1705,14064]
if y.loc[test].value_counts().reindex(classes).tolist()!=target:
    raise ValueError("Class counts differ from Table 10.")


# ======================================================================
# 2. GCS: match the paper’s test counts
# From: ml-discussion/cnn/GCS-UAV3/2-gcs_round4_cnn.py, lines 342-345
# ======================================================================
target=dict(zip(['Benign','Bruteforce','DDoS','De-authentication','DoS','Evil Twin','Fake Landing','MITM','Reconnaissance','Scanning'],
                [19,2032,18773,264,41337,12,98,494,2857,8893]))
need=Counter(target)
need.subtract(labels[part==2])


# ======================================================================
# 3. GCS: the five trials of Round 4
# From: ml-discussion/cnn/GCS-UAV3/2-gcs_round4_cnn.py, lines 123-123
# ======================================================================
PLAN = [("42a",42),("42b",42),("43",43),("44",44),("45",45)]


# ======================================================================
# 4. GCS: run each trial from the start
# From: ml-discussion/cnn/GCS-UAV3/2-gcs_round4_cnn.py, lines 517-525
# ======================================================================
for tag,seed in PLAN:
    dest=out/tag
    if dest.exists():
        print("Already completed",tag)
        continue
    print("Starting trial",tag,"with training seed",seed,flush=True)
    tmp=root/("trial-"+uuid.uuid4().hex)
    run(root,tmp,seed)
    tmp.rename(dest)


# ======================================================================
# 5. GCS: training and choosing the epoch
# From: ml-discussion/cnn/GCS-UAV3/2-gcs_round4_cnn.py, lines 216-233
# ======================================================================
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


# ======================================================================
# 6. GCS: average of the seeds
# From: ml-discussion/cnn/GCS-UAV3/2-gcs_round4_cnn.py, lines 419-422
# ======================================================================
metrics=["accuracy","macro_f1","dos_recall","deauth_recall"]
summary=table.loc[["43","44","45"],metrics].agg(["mean","std","min","max"])
summary.loc["range"]=summary.loc["max"]-summary.loc["min"]
summary.to_csv(out/"across_seeds.csv")
