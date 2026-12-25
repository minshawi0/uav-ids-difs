"""Omar: the code you explain.

Parts copied from the project so you can study and show them. This file is not meant to be run on its own.
The full files are named above each part.
"""


# ======================================================================
# 1. Build the CNN
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 272-295
# ======================================================================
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


# ======================================================================
# 2. Class weights and optimizer
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 377-381
# ======================================================================
net = model(len(names), len(classes)).to(device)
weights = torch.bincount(y).float().reciprocal()
loss = nn.CrossEntropyLoss(weight=weights.to(device))
opt = torch.optim.Adam(net.parameters(), lr=0.001)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, patience=3)


# ======================================================================
# 3. Train one epoch
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 384-391
# ======================================================================
for epoch in range(1, epochs + 1):
    net.train()
    for idx in torch.randperm(len(x)).split(batch):
        opt.zero_grad()
        loss(net(x[idx].to(device)), y[idx].to(device)).backward()
        opt.step()
    logits = predict(net, vx, device)
    value = nn.functional.cross_entropy(logits, vy, weight=weights).item()


# ======================================================================
# 4. Save the best and stop early
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 403-408
# ======================================================================
scheduler.step(value)
if value < best:
    best, best_epoch = value, epoch
    torch.save(net.state_dict(), out / "best.pt")
if epoch - best_epoch >= patience:
    break


# ======================================================================
# 5. Test
# From: ml-discussion/cnn/UAV-UAV1/2-uav_round2_cnn.py, lines 409-413
# ======================================================================
net.load_state_dict(torch.load(out / "best.pt", map_location=device, weights_only=True))
pred = predict(net, tx, device).argmax(1).numpy()
report = classification_report(
    ty.numpy(), pred, target_names=classes, output_dict=True, zero_division=0
)
