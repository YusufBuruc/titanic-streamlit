"""Titanic hayatta kalma modeli: veri indirme, ön işleme, model karşılaştırma ve kaydetme.

Çalıştırma:  python train.py
Çıktılar:    model/titanic_model.joblib, model/metrics.json,
             reports/feature_importance.png, reports/model_comparison.png
"""

import json
import warnings
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.datasets import fetch_openml
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from features import CATEGORICAL, FEATURE_LABELS, FEATURES, NUMERIC, TARGET, build_feature_frame

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "titanic.csv"
MODEL_DIR = ROOT / "model"
REPORT_DIR = ROOT / "reports"
RANDOM_STATE = 42

# Hedef değişkeni sızdıran veya modelde kullanılmayan sütunlar
LEAKY_COLUMNS = ["boat", "body"]
UNUSED_COLUMNS = ["home.dest", "ticket", "cabin"]


def load_data() -> pd.DataFrame:
    """OpenML'den Titanic verisini indirir (ilk seferde) ve data/titanic.csv olarak önbelleğe alır."""
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)
    print("OpenML'den Titanic verisi indiriliyor...")
    # sklearn'ün pandas ARFF ayrıştırıcısı pandas 3 ile uyumsuz; liac-arff kullanılıyor
    bunch = fetch_openml("titanic", version=1, as_frame=True, parser="liac-arff")
    df = bunch.frame
    DATA_PATH.parent.mkdir(exist_ok=True)
    df.to_csv(DATA_PATH, index=False)
    return pd.read_csv(DATA_PATH)


def build_preprocessor() -> ColumnTransformer:
    numeric = Pipeline(
        [("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]
    )
    categorical = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer([("num", numeric, NUMERIC), ("cat", categorical, CATEGORICAL)])


CANDIDATES = {
    "Lojistik Regresyon": (
        LogisticRegression(max_iter=2000),
        {"model__C": [0.01, 0.1, 1, 10, 100]},
    ),
    "Random Forest": (
        RandomForestClassifier(random_state=RANDOM_STATE),
        {
            "model__n_estimators": [200, 400],
            "model__max_depth": [4, 6, 8, None],
            "model__min_samples_leaf": [1, 3],
        },
    ),
    "Gradient Boosting": (
        GradientBoostingClassifier(random_state=RANDOM_STATE),
        {
            "model__n_estimators": [100, 200],
            "model__learning_rate": [0.05, 0.1],
            "model__max_depth": [2, 3],
        },
    ),
}


def test_metrics(model, X_test, y_test) -> dict:
    pred = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]
    return {
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred),
        "recall": recall_score(y_test, pred),
        "f1": f1_score(y_test, pred),
        "roc_auc": roc_auc_score(y_test, proba),
    }


def clean_params(params: dict) -> dict:
    return {k.replace("model__", ""): v for k, v in params.items()}


# ---- Grafikler (rapor için statik PNG) ----
INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
SERIES_1 = "#257de0"
SERIES_2 = "#f47230"


def _style_axes(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(AXIS)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=INK_2, labelsize=9)
    ax.set_axisbelow(True)


def plot_feature_importance(importance: list, path: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    items = sorted(importance, key=lambda d: d["mean"])
    labels = [d["label"] for d in items]
    values = [d["mean"] * 100 for d in items]

    fig, ax = plt.subplots(figsize=(6.4, 2.45), dpi=200)
    ax.barh(labels, values, height=0.55, color=SERIES_1)
    ax.axvline(0, color=AXIS, linewidth=1)
    _style_axes(ax)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, colors=INK, labelsize=9)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    span = max(values) - min(0, min(values))
    for y, v in enumerate(values):
        ax.text(v + span * 0.015 if v >= 0 else span * 0.015, y, f"{v:.1f}".replace(".", ","),
                va="center", ha="left", fontsize=8.5, color=INK)
    ax.set_xlim(min(0, min(values)) - span * 0.02, max(values) + span * 0.12)
    ax.set_xlabel("Özellik karıştırıldığında doğruluktaki ortalama düşüş (yüzde puan)",
                  color=INK_2, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def plot_model_comparison(comparison: list, path: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    names = [c["model"] for c in comparison][::-1]
    cv = [c["cv_accuracy"] * 100 for c in comparison][::-1]
    cv_std = [c["cv_std"] * 100 for c in comparison][::-1]
    test = [c["test_accuracy"] * 100 for c in comparison][::-1]
    y = np.arange(len(names))

    fig, ax = plt.subplots(figsize=(6.4, 2.4), dpi=200)
    ax.hlines(y, [c - s for c, s in zip(cv, cv_std)], [c + s for c, s in zip(cv, cv_std)],
              color=SERIES_1, linewidth=2, alpha=0.35)
    ax.scatter(cv, y, s=70, color=SERIES_1, edgecolor="white", linewidth=2, zorder=3,
               label="5-katlı CV doğruluğu (± std)")
    ax.scatter(test, y, s=70, color=SERIES_2, edgecolor="white", linewidth=2, zorder=3,
               marker="D", label="Test doğruluğu")
    for yi, c, t in zip(y, cv, test):
        ax.text(max(c, t) + 0.9, yi, f"test %{t:.1f}".replace(".", ","), va="center",
                fontsize=8.5, color=INK)
    _style_axes(ax)
    ax.spines["left"].set_visible(False)
    ax.set_yticks(y, names)
    ax.tick_params(axis="y", length=0, colors=INK, labelsize=9)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    lo = min(min(cv) - max(cv_std), min(test)) - 2
    hi = max(max(cv) + max(cv_std), max(test)) + 5
    ax.set_xlim(lo, hi)
    ax.set_ylim(-0.6, len(names) - 0.4)
    ax.set_xlabel("Doğruluk (%)", color=INK_2, fontsize=8.5)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False,
              fontsize=8.5, labelcolor=INK_2)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def main():
    warnings.filterwarnings("ignore", category=UserWarning)
    MODEL_DIR.mkdir(exist_ok=True)
    REPORT_DIR.mkdir(exist_ok=True)

    raw = load_data().drop(columns=LEAKY_COLUMNS + UNUSED_COLUMNS)
    X = build_feature_frame(raw)
    y = raw[TARGET].astype(int)
    print(f"Veri: {len(X)} yolcu, hayatta kalma oranı %{y.mean() * 100:.1f}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    comparison, fitted = [], {}
    for name, (estimator, grid) in CANDIDATES.items():
        pipe = Pipeline([("prep", build_preprocessor()), ("model", estimator)])
        search = GridSearchCV(pipe, grid, cv=cv, scoring="accuracy", n_jobs=-1)
        search.fit(X_train, y_train)
        best_idx = search.best_index_
        metrics = test_metrics(search.best_estimator_, X_test, y_test)
        comparison.append(
            {
                "model": name,
                "cv_accuracy": float(search.best_score_),
                "cv_std": float(search.cv_results_["std_test_score"][best_idx]),
                "test_accuracy": metrics["accuracy"],
                "test_f1": metrics["f1"],
                "test_roc_auc": metrics["roc_auc"],
                "best_params": clean_params(search.best_params_),
                "n_candidates": len(search.cv_results_["params"]),
            }
        )
        fitted[name] = search.best_estimator_
        print(
            f"{name:20s} CV %{search.best_score_ * 100:.1f} ± {comparison[-1]['cv_std'] * 100:.1f} | "
            f"test %{metrics['accuracy'] * 100:.1f} | F1 {metrics['f1']:.3f} | "
            f"AUC {metrics['roc_auc']:.3f} | {clean_params(search.best_params_)}"
        )

    # Model seçimi test setine değil, çapraz doğrulama skoruna göre yapılır
    best = max(comparison, key=lambda c: c["cv_accuracy"])
    model = fitted[best["model"]]
    final = test_metrics(model, X_test, y_test)
    cm = confusion_matrix(y_test, model.predict(X_test)).tolist()
    print(f"\nSeçilen model: {best['model']} -> test doğruluğu %{final['accuracy'] * 100:.1f}")

    perm = permutation_importance(
        model, X_test, y_test, n_repeats=20, random_state=RANDOM_STATE, scoring="accuracy"
    )
    importance = sorted(
        (
            {
                "feature": f,
                "label": FEATURE_LABELS[f],
                "mean": float(perm.importances_mean[i]),
                "std": float(perm.importances_std[i]),
            }
            for i, f in enumerate(FEATURES)
        ),
        key=lambda d: d["mean"],
        reverse=True,
    )

    joblib.dump(model, MODEL_DIR / "titanic_model.joblib")

    stats = {
        "n_rows": int(len(X)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "survival_rate": float(y.mean()),
        "missing": {k: int(v) for k, v in X.isna().sum().items() if v > 0},
        "ranges": {
            c: {"min": float(X[c].min()), "max": float(X[c].max()), "median": float(X[c].median())}
            for c in NUMERIC
        },
        "title_counts": {k: int(v) for k, v in X["title"].value_counts().items()},
    }
    metrics_out = {
        "trained_at": datetime.now().isoformat(timespec="seconds"),
        "sklearn_version": sklearn.__version__,
        "dataset": stats,
        "comparison": comparison,
        "best_model": {"name": best["model"], "params": best["best_params"],
                       "cv_accuracy": best["cv_accuracy"], "cv_std": best["cv_std"]},
        "test_metrics": final,
        "confusion_matrix": cm,
        "feature_importance": importance,
    }
    with open(MODEL_DIR / "metrics.json", "w", encoding="utf-8") as fh:
        json.dump(metrics_out, fh, ensure_ascii=False, indent=2)

    plot_feature_importance(importance, REPORT_DIR / "feature_importance.png")
    plot_model_comparison(comparison, REPORT_DIR / "model_comparison.png")
    print("Kaydedildi: model/titanic_model.joblib, model/metrics.json, reports/*.png")


if __name__ == "__main__":
    main()
