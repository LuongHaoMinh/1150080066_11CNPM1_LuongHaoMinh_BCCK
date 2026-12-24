"""Baseline học sâu mức ký tự cho tên miền (PyTorch, CPU): char-CNN và char-BiLSTM.

Thiết kế theo các công trình phát hiện phishing từ URL (Aljofey et al. 2020 – char-CNN; Alshingiti et al. 2023 –
CNN/LSTM), thu nhỏ cho tên miền (eTLD+1, tối đa 48 ký tự) và CPU.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd

ALPHABET = "abcdefghijklmnopqrstuvwxyz0123456789-."
MAXLEN = 48


def encode(domains, maxlen: int = MAXLEN) -> np.ndarray:
    idx = {c: i + 2 for i, c in enumerate(ALPHABET)}          # 0 = PAD, 1 = UNK
    out = np.zeros((len(domains), maxlen), dtype=np.int64)
    for r, d in enumerate(domains):
        d = str(d).lower()[-maxlen:]                           # giữ phần cuối (gồm TLD) nếu quá dài
        for c_i, ch in enumerate(d):
            out[r, c_i] = idx.get(ch, 1)
    return out


def _build(kind: str):
    import torch
    import torch.nn as nn

    class CharCNN(nn.Module):
        def __init__(self, vocab=len(ALPHABET) + 2, emb=32, filters=64, ks=(3, 4, 5)):
            super().__init__()
            self.emb = nn.Embedding(vocab, emb, padding_idx=0)
            self.convs = nn.ModuleList([nn.Conv1d(emb, filters, k, padding=k // 2) for k in ks])
            self.drop = nn.Dropout(0.3)
            self.fc1 = nn.Linear(filters * len(ks), 64)
            self.out = nn.Linear(64, 1)

        def forward(self, x):
            e = self.emb(x).transpose(1, 2)                       # B x E x L
            h = torch.cat([torch.relu(c(e)).max(dim=2).values for c in self.convs], dim=1)
            return self.out(self.drop(torch.relu(self.fc1(self.drop(h))))).squeeze(1)

    class CharBiLSTM(nn.Module):
        def __init__(self, vocab=len(ALPHABET) + 2, emb=32, hidden=64):
            super().__init__()
            self.emb = nn.Embedding(vocab, emb, padding_idx=0)
            self.lstm = nn.LSTM(emb, hidden, batch_first=True, bidirectional=True)
            self.drop = nn.Dropout(0.3)
            self.fc1 = nn.Linear(2 * hidden, 64)
            self.out = nn.Linear(64, 1)

        def forward(self, x):
            h, _ = self.lstm(self.emb(x))
            mask = (x > 0).unsqueeze(2)
            h = h.masked_fill(~mask, -1e4).max(dim=1).values      # max-pool trên các vị trí thật
            return self.out(self.drop(torch.relu(self.fc1(self.drop(h))))).squeeze(1)

    return {"cnn": CharCNN, "bilstm": CharBiLSTM}[kind]()


@dataclass
class CharDLModel:
    kind: str                     # "cnn" | "bilstm"
    seed: int = 0
    epochs: int = 15
    batch: int = 256
    lr: float = 1e-3
    patience: int = 2
    features: list = field(default_factory=lambda: ["domain"])
    net: Optional[object] = None
    n_params: int = 0
    history: list = field(default_factory=list)

    def fit(self, X: pd.DataFrame, y: np.ndarray, X_val: pd.DataFrame | None = None, y_val=None):
        import torch
        torch.manual_seed(self.seed)
        np.random.seed(self.seed)
        torch.set_num_threads(4)
        self.net = _build(self.kind)
        self.n_params = sum(p.numel() for p in self.net.parameters())
        xt = torch.tensor(encode(X["domain"].values))
        yt = torch.tensor(np.asarray(y, dtype=np.float32))
        pos = max(float(yt.sum()), 1.0)
        lossf = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor((len(yt) - pos) / pos))
        opt = torch.optim.Adam(self.net.parameters(), lr=self.lr)
        if X_val is not None:
            xv = torch.tensor(encode(X_val["domain"].values))
            yv = torch.tensor(np.asarray(y_val, dtype=np.float32))
        best, best_state, bad = np.inf, None, 0
        g = torch.Generator().manual_seed(self.seed)
        for ep in range(self.epochs):
            self.net.train()
            perm = torch.randperm(len(xt), generator=g)
            tot = 0.0
            for i in range(0, len(xt), self.batch):
                b = perm[i:i + self.batch]
                opt.zero_grad()
                loss = lossf(self.net(xt[b]), yt[b])
                loss.backward()
                opt.step()
                tot += float(loss) * len(b)
            rec = {"epoch": ep + 1, "train_loss": tot / len(xt)}
            if X_val is not None:
                self.net.eval()
                with torch.no_grad():
                    vl = float(lossf(self.net(xv), yv))
                rec["val_loss"] = vl
                if vl < best - 1e-4:
                    best, bad = vl, 0
                    best_state = {k: v.clone() for k, v in self.net.state_dict().items()}
                else:
                    bad += 1
            self.history.append(rec)
            if X_val is not None and bad >= self.patience:
                break
        if best_state is not None:
            self.net.load_state_dict(best_state)       # early stopping: lấy trạng thái val-loss tốt nhất
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        import torch
        self.net.eval()
        x = torch.tensor(encode(X["domain"].values))
        out = []
        with torch.no_grad():
            for i in range(0, len(x), 2048):
                out.append(torch.sigmoid(self.net(x[i:i + 2048])).numpy())
        return np.concatenate(out)
