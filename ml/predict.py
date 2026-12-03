"""Production inference helper for Member 2 ML classifier (used by Backend & Verifier V6)."""
from __future__ import annotations

import argparse
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml.features import FEATURE_COLUMNS, extract_session_features, group_events_to_sessions

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = ROOT / "models" / "rf_calibrated.joblib"


@lru_cache(maxsize=4)
def load_model(model_path: str = str(DEFAULT_MODEL_PATH)):
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(f"Trained model not found at {path}. Run `python ml/train.py` first.")
    return joblib.load(path)


def predict_session(session: dict[str, Any], model_path: Path | None = None) -> dict[str, Any]:
    """Classify a single anonymized Cowrie session and return calibrated confidence."""
    clf = load_model(str(model_path or DEFAULT_MODEL_PATH))
    feats = extract_session_features(session)
    X = pd.DataFrame([feats], columns=FEATURE_COLUMNS)
    probs = clf.predict_proba(X)[0]
    best_idx = int(np.argmax(probs))

    return {
        "session_id": session.get("session_id", "unknown"),
        "prediction": str(clf.classes_[best_idx]),
        "confidence": round(float(probs[best_idx]), 4),
        "probabilities": {str(c): round(float(p), 4) for c, p in zip(clf.classes_, probs)},
        "features": {k: round(float(v), 4) for k, v in feats.items()},
    }


def predict_batch(sessions: list[dict[str, Any]], model_path: Path | None = None) -> list[dict[str, Any]]:
    """Classify a batch of anonymized Cowrie sessions."""
    if not sessions:
        return []
    clf = load_model(str(model_path or DEFAULT_MODEL_PATH))
    rows = [extract_session_features(s) for s in sessions]
    X = pd.DataFrame(rows, columns=FEATURE_COLUMNS)
    prob_matrix = clf.predict_proba(X)

    results: list[dict[str, Any]] = []
    for session, feats, probs in zip(sessions, rows, prob_matrix):
        best_idx = int(np.argmax(probs))
        results.append(
            {
                "session_id": session.get("session_id", "unknown"),
                "prediction": str(clf.classes_[best_idx]),
                "confidence": round(float(probs[best_idx]), 4),
                "probabilities": {str(c): round(float(p), 4) for c, p in zip(clf.classes_, probs)},
                "features": {k: round(float(v), 4) for k, v in feats.items()},
            }
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ML session classification on Cowrie JSONL.")
    parser.add_argument("--input", required=True, help="Path to input JSONL (sessions or flat events).")
    parser.add_argument("--output", help="Optional path to write predictions JSONL.")
    parser.add_argument("--flat-events", action="store_true", help="Group flat Cowrie events by session ID first.")
    args = parser.parse_args()

    in_path = Path(args.input)
    records = [json.loads(line) for line in in_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    sessions = group_events_to_sessions(records) if args.flat_events else records
    preds = predict_batch(sessions)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text("\n".join(json.dumps(p) for p in preds) + "\n", encoding="utf-8")
        print(f"Wrote {len(preds)} predictions -> {out_path}")
    else:
        for p in preds[:10]:
            print(json.dumps(p))


if __name__ == "__main__":
    main()
