"""Standalone ML evaluation script: per-class metrics, ECE, calibration curve & report."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from data.generate_synthetic import CLASSES
from ml.features import sessions_to_dataframe


def expected_calibration_error(y_true: np.ndarray, y_prob: np.ndarray, classes: list[str], n_bins: int = 10) -> float:
    """Compute top-label Expected Calibration Error (ECE)."""
    pred_idx = np.argmax(y_prob, axis=1)
    confidences = y_prob[np.arange(len(y_prob)), pred_idx]
    preds = np.array([classes[i] for i in pred_idx])
    correct = (preds == y_true).astype(float)

    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for b0, b1 in zip(bins[:-1], bins[1:]):
        mask = (confidences > b0) & (confidences <= b1) if b0 > 0 else (confidences >= b0) & (confidences <= b1)
        if np.any(mask):
            ece += (np.sum(mask) / len(y_true)) * abs(np.mean(correct[mask]) - np.mean(confidences[mask]))
    return float(ece)


def plot_calibration_curve(
    y_true: np.ndarray,
    rf_prob: np.ndarray,
    lr_prob: np.ndarray,
    rf_classes: list[str],
    lr_classes: list[str],
    out_path: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(5.2, 4.0), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    ax.plot([0, 1], [0, 1], "--", color="#6F4529", lw=1.2, label="Perfect calibration")

    for name, probs, cls, col in [
        ("Calibrated Random Forest", rf_prob, rf_classes, "#D96B27"),
        ("Logistic Regression", lr_prob, lr_classes, "#432818"),
    ]:
        pred_idx = np.argmax(probs, axis=1)
        conf = probs[np.arange(len(probs)), pred_idx]
        corr = (np.array([cls[i] for i in pred_idx]) == y_true).astype(float)
        bins = np.linspace(0.0, 1.0, 8)
        xs, ys = [], []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (conf >= b0) & (conf <= b1) if b0 == 0 else (conf > b0) & (conf <= b1)
            if np.sum(m) >= 3:
                xs.append(np.mean(conf[m]))
                ys.append(np.mean(corr[m]))
        ax.plot(xs, ys, "o-", color=col, lw=2.0, markersize=5, label=name)

    ax.set_xlabel("Mean Predicted Confidence", fontsize=9.5, fontweight="bold", color="#432818")
    ax.set_ylabel("Empirical Accuracy", fontsize=9.5, fontweight="bold", color="#432818")
    ax.set_title("Reliability Diagram (Test n=300)", fontsize=10, fontweight="bold", color="#432818", pad=8)
    ax.legend(fontsize=8.5, loc="lower right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    fig.savefig(out_path, dpi=220, facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    data_file = ROOT / "data" / "synthetic_sessions.jsonl"
    with data_file.open("r", encoding="utf-8") as f:
        sessions = [json.loads(line) for line in f]

    X, y = sessions_to_dataframe(sessions)
    assert y is not None
    _, X_test, _, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)

    rf = joblib.load(ROOT / "models" / "rf_calibrated.joblib")
    lr = joblib.load(ROOT / "models" / "logreg_baseline.joblib")

    rf_pred = rf.predict(X_test)
    rf_prob = rf.predict_proba(X_test)
    lr_pred = lr.predict(X_test)
    lr_prob = lr.predict_proba(X_test)

    y_arr = y_test.to_numpy()
    rf_ece = expected_calibration_error(y_arr, rf_prob, list(rf.classes_))
    lr_ece = expected_calibration_error(y_arr, lr_prob, list(lr.classes_))

    plot_calibration_curve(
        y_arr,
        rf_prob,
        lr_prob,
        list(rf.classes_),
        list(lr.classes_),
        ROOT / "assets" / "calibration_curve_rf.png",
    )

    report_md = [
        "# Member 2 — ML Evaluation Report",
        "",
        f"- **Dataset:** {len(sessions)} synthetic Cowrie-format sessions (5 classes, 80/20 stratified split, test `n={len(X_test)}`)",
        f"- **Features:** {X.shape[1]} deterministic session-level features",
        "",
        "## Model Comparison (Test Set)",
        "",
        "| Model | Accuracy | Macro Precision | Macro Recall | Macro-F1 | ECE (Top-1) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
        f"| Logistic Regression (Baseline) | {accuracy_score(y_test, lr_pred):.4f} | {precision_score(y_test, lr_pred, average='macro'):.4f} | {recall_score(y_test, lr_pred, average='macro'):.4f} | {f1_score(y_test, lr_pred, average='macro'):.4f} | {lr_ece:.4f} |",
        f"| **Calibrated Random Forest (Primary)** | **{accuracy_score(y_test, rf_pred):.4f}** | **{precision_score(y_test, rf_pred, average='macro'):.4f}** | **{recall_score(y_test, rf_pred, average='macro'):.4f}** | **{f1_score(y_test, rf_pred, average='macro'):.4f}** | **{rf_ece:.4f}** |",
        "",
        "## Per-Class Breakdown (Calibrated Random Forest)",
        "",
        "```text",
        classification_report(y_test, rf_pred, digits=4),
        "```",
        "",
        "## Generated Artifacts",
        "- `models/rf_calibrated.joblib`",
        "- `models/logreg_baseline.joblib`",
        "- `assets/confusion_matrix_rf.png`",
        "- `assets/feature_importance_rf.png`",
        "- `assets/calibration_curve_rf.png`",
    ]
    out_md = ROOT / "ml" / "EVALUATION_REPORT.md"
    out_md.write_text("\n".join(report_md), encoding="utf-8")
    print(f"Saved {out_md} (RF ECE={rf_ece:.4f}, LogReg ECE={lr_ece:.4f})")


if __name__ == "__main__":
    main()
