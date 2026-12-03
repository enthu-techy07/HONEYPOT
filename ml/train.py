"""Train and evaluate Logistic Regression (baseline) and Calibrated Random Forest (primary)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from data.generate_synthetic import CLASSES, generate_dataset
from ml.features import FEATURE_COLUMNS, extract_session_features, sessions_to_dataframe

SHORT_LABELS = {
    "brute_force": "Brute Force",
    "post_auth_discovery": "Discovery",
    "download_attempt": "Download",
    "persistence_attempt": "Persistence",
    "benign_inconclusive": "Benign",
}


def multiclass_brier(y_true: np.ndarray, y_prob: np.ndarray, classes: list[str]) -> float:
    y_bin = np.zeros_like(y_prob)
    cls_to_idx = {c: i for i, c in enumerate(classes)}
    for i, label in enumerate(y_true):
        y_bin[i, cls_to_idx[label]] = 1.0
    return float(np.mean(np.sum((y_prob - y_bin) ** 2, axis=1)))


def plot_confusion_matrix(cm: np.ndarray, classes: list[str], out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.2, 4.2), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Oranges)
    tick_labels = [SHORT_LABELS[c] for c in classes]
    ax.set_xticks(np.arange(len(classes)))
    ax.set_yticks(np.arange(len(classes)))
    ax.set_xticklabels(tick_labels, rotation=28, ha="right", fontsize=8.5, color="#432818")
    ax.set_yticklabels(tick_labels, fontsize=8.5, color="#432818")
    ax.set_ylabel("True Class", fontsize=9.5, fontweight="bold", color="#432818")
    ax.set_xlabel("Predicted Class", fontsize=9.5, fontweight="bold", color="#432818")
    ax.set_title("Random Forest Confusion Matrix (Test n=300)", fontsize=10, fontweight="bold", color="#432818", pad=10)

    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(
                j,
                i,
                format(cm[i, j], "d"),
                ha="center",
                va="center",
                fontsize=9,
                fontweight="bold",
                color="white" if cm[i, j] > thresh else "#432818",
            )

    plt.tight_layout()
    fig.savefig(out_path, dpi=220, facecolor="#FFFFFF")
    plt.close(fig)


def plot_feature_importance(importances: np.ndarray, out_path: Path) -> None:
    idx = np.argsort(importances)[-8:]
    names = [FEATURE_COLUMNS[i].replace("_", " ") for i in idx]
    vals = importances[idx]

    fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.barh(names, vals, color="#D96B27", edgecolor="#432818", linewidth=0.6)
    ax.set_xlabel("Relative Importance", fontsize=9, fontweight="bold", color="#432818")
    ax.set_title("Top Session Features (Random Forest)", fontsize=10, fontweight="bold", color="#432818", pad=8)
    ax.tick_params(axis="both", labelsize=8.5, colors="#432818")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    fig.savefig(out_path, dpi=220, facecolor="#FFFFFF")
    plt.close(fig)


def predict_session(session: dict, model_path: Path | None = None) -> dict:
    if model_path is None:
        model_path = ROOT / "models" / "rf_calibrated.joblib"
    clf = joblib.load(model_path)
    feats = extract_session_features(session)
    import pandas as pd

    X = pd.DataFrame([feats], columns=FEATURE_COLUMNS)
    probs = clf.predict_proba(X)[0]
    best_idx = int(np.argmax(probs))
    return {
        "session_id": session.get("session_id", "unknown"),
        "prediction": str(clf.classes_[best_idx]),
        "confidence": round(float(probs[best_idx]), 4),
        "probabilities": {str(c): round(float(p), 4) for c, p in zip(clf.classes_, probs)},
    }


def main() -> None:
    data_file = ROOT / "data" / "synthetic_sessions.jsonl"
    if not data_file.exists():
        sessions = generate_dataset(1500, seed=42)
        data_file.parent.mkdir(parents=True, exist_ok=True)
        with data_file.open("w", encoding="utf-8") as f:
            for s in sessions:
                f.write(json.dumps(s) + "\n")
    else:
        with data_file.open("r", encoding="utf-8") as f:
            sessions = [json.loads(line) for line in f]

    X, y = sessions_to_dataframe(sessions)
    assert y is not None

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # 1. Baseline: Logistic Regression
    logreg = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )
    logreg.fit(X_train, y_train)
    lr_pred = logreg.predict(X_test)
    lr_prob = logreg.predict_proba(X_test)

    # 2. Primary: Random Forest + Isotonic/Sigmoid Calibration
    base_rf = RandomForestClassifier(
        n_estimators=200, max_depth=10, min_samples_leaf=2, random_state=42
    )
    base_rf.fit(X_train, y_train)

    rf_cal = CalibratedClassifierCV(
        RandomForestClassifier(n_estimators=200, max_depth=10, min_samples_leaf=2, random_state=42),
        method="sigmoid",
        cv=5,
    )
    rf_cal.fit(X_train, y_train)
    rf_pred = rf_cal.predict(X_test)
    rf_prob = rf_cal.predict_proba(X_test)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    rf_cv_f1 = cross_val_score(base_rf, X_train, y_train, cv=cv, scoring="f1_macro")

    classes_order = list(rf_cal.classes_)
    cm = confusion_matrix(y_test, rf_pred, labels=CLASSES)

    summary = {
        "dataset": {
            "total_sessions": len(sessions),
            "train_sessions": len(X_train),
            "test_sessions": len(X_test),
            "classes": CLASSES,
            "num_features": len(FEATURE_COLUMNS),
        },
        "logistic_regression": {
            "accuracy": round(float(accuracy_score(y_test, lr_pred)), 4),
            "precision_macro": round(float(precision_score(y_test, lr_pred, average="macro")), 4),
            "recall_macro": round(float(recall_score(y_test, lr_pred, average="macro")), 4),
            "f1_macro": round(float(f1_score(y_test, lr_pred, average="macro")), 4),
            "brier_multiclass": round(multiclass_brier(y_test.to_numpy(), lr_prob, list(logreg.classes_)), 4),
        },
        "random_forest_calibrated": {
            "accuracy": round(float(accuracy_score(y_test, rf_pred)), 4),
            "precision_macro": round(float(precision_score(y_test, rf_pred, average="macro")), 4),
            "recall_macro": round(float(recall_score(y_test, rf_pred, average="macro")), 4),
            "f1_macro": round(float(f1_score(y_test, rf_pred, average="macro")), 4),
            "cv5_f1_macro_mean": round(float(rf_cv_f1.mean()), 4),
            "cv5_f1_macro_std": round(float(rf_cv_f1.std()), 4),
            "brier_multiclass": round(multiclass_brier(y_test.to_numpy(), rf_prob, classes_order), 4),
        },
        "classification_report": classification_report(y_test, rf_pred, output_dict=True),
    }

    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "assets").mkdir(exist_ok=True)
    joblib.dump(rf_cal, ROOT / "models" / "rf_calibrated.joblib")
    joblib.dump(logreg, ROOT / "models" / "logreg_baseline.joblib")

    with (ROOT / "ml" / "metrics_summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    plot_confusion_matrix(cm, CLASSES, ROOT / "assets" / "confusion_matrix_rf.png")
    plot_feature_importance(base_rf.feature_importances_, ROOT / "assets" / "feature_importance_rf.png")

    print(json.dumps(summary["logistic_regression"], indent=2))
    print(json.dumps(summary["random_forest_calibrated"], indent=2))


if __name__ == "__main__":
    main()
