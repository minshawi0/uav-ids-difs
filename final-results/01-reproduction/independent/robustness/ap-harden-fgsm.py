"""Offline AP model-space defensive hardening; no raw traffic or modified inputs exported."""
import json
import hashlib
from pathlib import Path

import art
from art.estimators.classification import PyTorchClassifier
from art.attacks.evasion import FastGradientMethod

# Reuse the original notebook definitions, not its training cells.
root = Path.cwd()
nb = json.loads((root / "part1/AP-Round-2.ipynb").read_text())
exec("".join(nb["cells"][4]["source"]))

torch.set_num_threads(4)
torch.set_num_interop_threads(1)
torch.manual_seed(42)
np.random.seed(42)

work = Path.home() / "uav-robustness/ap"
base = root / "final-results/01-reproduction/01-access-point/round-2"
out = work / "hardened-fgsm"
data = np.load(work / "training-cohorts.npz", allow_pickle=False)
x = data["train_x"].astype(np.float32)[:, None, :]
y = data["train_y"].astype(np.int64)
vx = torch.from_numpy(data["val_x"].astype(np.float32))[:, None, :]
vy = torch.from_numpy(data["val_y"].astype(np.int64))
assert x.shape == (441867, 1, 50) and vx.shape == (63124, 1, 50)
assert y.shape == (441867,) and vy.shape == (63124,)
assert np.isfinite(x).all() and torch.isfinite(vx).all()
assert set(y.tolist()) == set(range(11))

out.mkdir(exist_ok=False)
settings = {
    "scope": "offline standardized tensor-space defensive hardening; not functional network traffic",
    "initial_checkpoint_sha256": hashlib.sha256((base / "best.pt").read_bytes()).hexdigest(),
    "training_cohorts_sha256": hashlib.sha256((work / "training-cohorts.npz").read_bytes()).hexdigest(),
    "art": art.__version__, "torch": str(torch.__version__), "seed": 42,
    "augmentation": "static full-input FGSM on training data only, equal clean/augmented mix",
    "epsilon": 0.1, "evaluation_batch": 128, "training_batch": 2048,
    "max_epochs": 20, "patience": 5, "learning_rate": 0.001,
    "selection": "minimum weighted clean validation loss",
    "test_used_in_training": False,
    "note": "Independent protocol assumptions, not confirmed paper retraining settings."
}
(out / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")

original = model(50, 11)
original.load_state_dict(torch.load(base / "best.pt", map_location="cpu", weights_only=True))
original.eval()
classifier = PyTorchClassifier(model=original, loss=torch.nn.CrossEntropyLoss(),
    input_shape=(1, 50), nb_classes=11, device_type="cpu")
evaluator = FastGradientMethod(estimator=classifier, norm=np.inf, eps=0.1,
    targeted=False, batch_size=128)

# The training augmentation stays in RAM and is never written to disk.
aug = np.empty_like(x)
for start in range(0, len(y), 4096):
    end = min(start + 4096, len(y))
    aug[start:end] = evaluator.generate(x=x[start:end], y=np.eye(11, dtype=np.float32)[y[start:end]])
    print(f"Defensive training augmentation {end}/{len(y)}", flush=True)
assert np.isfinite(aug).all()
del evaluator, classifier, original

train_x = torch.from_numpy(np.concatenate([x, aug], axis=0))
train_y = torch.from_numpy(np.tile(y, 2))
del aug, x, data

net = model(50, 11)
net.load_state_dict(torch.load(base / "best.pt", map_location="cpu", weights_only=True))
weights = torch.bincount(train_y).float().reciprocal()
loss_fn = torch.nn.CrossEntropyLoss(weight=weights)
optimizer = torch.optim.Adam(net.parameters(), lr=0.001)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=3)
history = []
best = float("inf")
best_epoch = 0

for epoch in range(1, 21):
    net.train()
    for idx in torch.randperm(len(train_y)).split(2048):
        optimizer.zero_grad(set_to_none=True)
        loss = loss_fn(net(train_x[idx]), train_y[idx])
        if not torch.isfinite(loss):
            raise ArithmeticError("Non-finite training loss")
        loss.backward()
        optimizer.step()
    net.eval()
    with torch.no_grad():
        logits = torch.cat([net(batch) for batch in vx.split(128)])
        validation_loss = float(loss_fn(logits, vy))
        validation_accuracy = float((logits.argmax(1) == vy).float().mean())
    if not np.isfinite(validation_loss):
        raise ArithmeticError("Non-finite validation loss")
    scheduler.step(validation_loss)
    history.append({"epoch": epoch, "validation_loss": validation_loss,
        "validation_accuracy": validation_accuracy, "learning_rate": optimizer.param_groups[0]["lr"]})
    pd.DataFrame(history).to_csv(out / "history.csv", index=False)
    if validation_loss < best:
        best, best_epoch = validation_loss, epoch
        torch.save(net.state_dict(), out / "best.pt")
    print(f"Epoch {epoch}/20 | val loss {validation_loss:.6f} | val accuracy {validation_accuracy:.4%} | best {best_epoch}", flush=True)
    if epoch - best_epoch >= 5:
        break

print("Hardened checkpoint:", out / "best.pt")
print("Best epoch:", best_epoch)
print("Best validation loss:", best)
print("Checkpoint SHA256:", hashlib.sha256((out / "best.pt").read_bytes()).hexdigest())
