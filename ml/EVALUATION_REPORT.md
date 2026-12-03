# Member 2 — ML Evaluation Report

- **Dataset:** 1500 synthetic Cowrie-format sessions (5 classes, 80/20 stratified split, test `n=300`)
- **Features:** 13 deterministic session-level features

## Model Comparison (Test Set)

| Model | Accuracy | Macro Precision | Macro Recall | Macro-F1 | ECE (Top-1) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression (Baseline) | 0.9700 | 0.9705 | 0.9700 | 0.9698 | 0.0340 |
| **Calibrated Random Forest (Primary)** | **0.9833** | **0.9842** | **0.9833** | **0.9833** | **0.0386** |

## Per-Class Breakdown (Calibrated Random Forest)

```text
                     precision    recall  f1-score   support

benign_inconclusive     0.9836    1.0000    0.9917        60
        brute_force     1.0000    1.0000    1.0000        60
   download_attempt     1.0000    0.9333    0.9655        60
persistence_attempt     1.0000    0.9833    0.9916        60
post_auth_discovery     0.9375    1.0000    0.9677        60

           accuracy                         0.9833       300
          macro avg     0.9842    0.9833    0.9833       300
       weighted avg     0.9842    0.9833    0.9833       300

```

## Generated Artifacts
- `models/rf_calibrated.joblib`
- `models/logreg_baseline.joblib`
- `assets/confusion_matrix_rf.png`
- `assets/feature_importance_rf.png`
- `assets/calibration_curve_rf.png`