"""Mô hình: baseline Logistic Regression và LightGBM (các biến thể theo nhóm đặc trưng)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .features import CATEGORICAL


class CategoryEncoder:
    """Mã hoá biến phân loại cho LightGBM chỉ dựa trên TẬP TRAIN (tránh rò rỉ):
    giá trị hiếm (< min_count) hoặc chưa thấy -> '__other__'."""

    def __init__(self, cols: list[str], min_count: int = 5):
        self.cols, self.min_count = cols, min_count
        self.cats: dict[str, list[str]] = {}

    def fit(self, X: pd.DataFrame):
        for c in self.cols:
            vc = X[c].fillna("__none__").astype(str).value_counts()
            self.cats[c] = sorted(vc[vc >= self.min_count].index.tolist()) + ["__other__"]
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        X = X.copy()
        for c in self.cols:
            v = X[c].fillna("__none__").astype(str)
            v = v.where(v.isin(self.cats[c]), "__other__")
            X[c] = pd.Categorical(v, categories=self.cats[c])
        return X


@dataclass
class LGBMModel:
    features: list[str]
    params: dict
    seed: int = 0
    model: Optional[lgb.LGBMClassifier] = None
    enc: Optional[CategoryEncoder] = None
    cat_cols: list[str] = field(default_factory=list)

    def fit(self, X: pd.DataFrame, y: np.ndarray):
        Xf = X[self.features]
        self.cat_cols = [c for c in self.features if c in CATEGORICAL]
        self.enc = CategoryEncoder(self.cat_cols).fit(Xf)
        Xf = self.enc.transform(Xf)
        pos = max(int(y.sum()), 1)
        self.model = lgb.LGBMClassifier(**self.params, random_state=self.seed,
                                        scale_pos_weight=(len(y) - pos) / pos,
                                        n_jobs=4, verbose=-1, deterministic=True, force_col_wise=True)
        self.model.fit(Xf, y, categorical_feature=self.cat_cols or "auto")
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        return self.model.predict_proba(self.enc.transform(X[self.features]))[:, 1]

    def contributions(self, X: pd.DataFrame) -> pd.DataFrame:
        """Giá trị SHAP (TreeSHAP của LightGBM) để giải thích và phân tích lỗi."""
        c = self.model.predict(self.enc.transform(X[self.features]), pred_contrib=True)
        return pd.DataFrame(c[:, :-1], columns=self.features, index=X.index)

    def importance(self) -> pd.Series:
        return pd.Series(self.model.booster_.feature_importance("gain"), index=self.features).sort_values(ascending=False)


@dataclass
class LogRegModel:
    """Baseline: Logistic Regression trên đặc trưng lexical thủ công + one-hot TLD."""
    features: list[str]
    params: dict
    seed: int = 0
    pipe: Optional[Pipeline] = None

    def fit(self, X: pd.DataFrame, y: np.ndarray):
        num = [c for c in self.features if c not in CATEGORICAL]
        cat = [c for c in self.features if c in CATEGORICAL]
        pre = ColumnTransformer([
            ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num),
            ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=5), cat),
        ])
        self.pipe = Pipeline([("pre", pre), ("lr", LogisticRegression(
            C=self.params.get("C", 1.0), max_iter=self.params.get("max_iter", 2000),
            class_weight="balanced", random_state=self.seed))])
        Xc = X[self.features].copy()
        for c in cat:
            Xc[c] = Xc[c].fillna("__none__").astype(str)
        self.pipe.fit(Xc, y)
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        Xc = X[self.features].copy()
        for c in [c for c in self.features if c in CATEGORICAL]:
            Xc[c] = Xc[c].fillna("__none__").astype(str)
        return self.pipe.predict_proba(Xc)[:, 1]


@dataclass
class CharNgramModel:
    """Baseline thứ 2: TF-IDF n-gram ký tự (2-5) trên tên miền + Logistic Regression."""
    params: dict
    seed: int = 0
    features: list[str] = field(default_factory=lambda: ["domain"])
    pipe: Optional[Pipeline] = None

    def fit(self, X: pd.DataFrame, y: np.ndarray):
        self.pipe = Pipeline([
            ("tf", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)),
            ("lr", LogisticRegression(C=self.params.get("C", 1.0) * 4, max_iter=self.params.get("max_iter", 2000),
                                      class_weight="balanced", random_state=self.seed)),
        ])
        self.pipe.fit(X["domain"].values, y)
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        return self.pipe.predict_proba(X["domain"].values)[:, 1]
