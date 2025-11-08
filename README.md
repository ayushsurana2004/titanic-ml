# Titanic ML — README

Small end-to-end project: train a RandomForest on the Titanic dataset, serve predictions via a Flask endpoint, and a Streamlit UI to call the endpoint.

## Repo layout
- data/ — raw CSVs (train.csv, test.csv)
- models/ — saved model.joblib and feature_columns.json
- notebooks/titanic_end_to_end.ipynb — training + save schema
- predict.py — Flask endpoint (project root)
- streamlit_app.py — Streamlit UI that POSTs to Flask
- src/ (optional) — helper scripts (preprocess.py, train.py)
- app/app.py — alternate Flask app file with run block

## Requirements
Create a venv and install:
  - Python 3.10+ recommended
  - Install with `pip install -r requirements.txt`

Mac example:
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt

(Requirements file is at project root: `requirements.txt`)

## Run the Flask model server
Recommended: run from repo root.

If using predict.py (uses Flask CLI style logging):
    export FLASK_APP=predict.py
    flask run --port 5001

Or run the app directly (app/app.py has a main block):
    python3 app/app.py

The server exposes POST /predict that accepts JSON:
Example payload fields: Age, SibSp, Parch, Fare, Sex ("male"/"female"), Embarked ("S"/"C"/"Q"), Pclass (1/2/3)

## Test the endpoint (curl)
From repo root (Mac / zsh):
    curl -s -X POST http://127.0.0.1:5001/predict \
      -H 'Content-Type: application/json' \
      -d '{"Age":29.7,"SibSp":0,"Parch":0,"Fare":6.45,"Sex":"male","Embarked":"S","Pclass":3}' | jq

The server prints debug logs (raw payload and encoded_features) to help troubleshoot encoding mismatches.

## Run Streamlit UI
Start Streamlit (from repo root):
    streamlit run streamlit_app.py

Streamlit will send requests to the Flask server (check `FLASK_URL` at top of streamlit_app.py).

## Common debugging notes
- Feature order matters: the Flask endpoint reindexes to `models/feature_columns.json`. Ensure that file matches training dummies exactly (case-sensitive).
- If Sex_male shows `0` but you expected `1`, check:
  - raw payload received by server (server prints this)
  - normalization in predict/preprocess (lower/strip)
  - presence and exact name `Sex_male` in `models/feature_columns.json`
- If model predicts "did not survive" despite female input, model decision may be due to other features or an encoding/order mismatch. Use `predict_proba` output and the encoded features debug print to inspect.

## Re-train / regenerate schema
- Use `notebooks/titanic_end_to_end.ipynb` or run your training script to recreate `models/model.joblib` and `models/feature_columns.json`.
- Ensure you save `feature_columns = list(X.columns)` after the exact preprocessing used during training.

## Files to inspect when things go wrong
- models/feature_columns.json
- models/model.joblib
- predict.py (or app/app.py) — preprocessing and reindexing
- streamlit_app.py — payload being sent

## Quick tips
- Always run Flask and Streamlit from the project root so relative paths resolve.
- Use the debug prints in the Flask server to confirm the encoded features the model receives.
- To compare your sample to training distribution, load `data/train.csv` and compute means for survivors vs non-survivors.

If you want, I can:
- regenerate a stricter predict.py that validates inputs and fails with clear messages,
- create a small `test_predict.py` script to exercise the endpoint and print debug info,
- or inspect your current `models/feature_columns.json` and point out mismatches.

```// filepath: /Users/ayushsurana/Desktop/titanic-ml/README.md
# Titanic ML — README

Small end-to-end project: train a RandomForest on the Titanic dataset, serve predictions via a Flask endpoint, and a Streamlit UI to call the endpoint.

## Repo layout
- data/ — raw CSVs (train.csv, test.csv)
- models/ — saved model.joblib and feature_columns.json
- notebooks/titanic_end_to_end.ipynb — training + save schema
- predict.py — Flask endpoint (project root)
- streamlit_app.py — Streamlit UI that POSTs to Flask
- src/ (optional) — helper scripts (preprocess.py, train.py)
- app/app.py — alternate Flask app file with run block

## Requirements
Create a venv and install:
  - Python 3.10+ recommended
  - Install with `pip install -r requirements.txt`

Mac example:
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt

(Requirements file is at project root: `requirements.txt`)

## Run the Flask model server
Recommended: run from repo root.

If using predict.py (uses Flask CLI style logging):
    export FLASK_APP=predict.py
    flask run --port 5001

Or run the app directly (app/app.py has a main block):
    python3 app/app.py

The server exposes POST /predict that accepts JSON:
Example payload fields: Age, SibSp, Parch, Fare, Sex ("male"/"female"), Embarked ("S"/"C"/"Q"), Pclass (1/2/3)

## Test the endpoint (curl)
From repo root (Mac / zsh):
    curl -s -X POST http://127.0.0.1:5001/predict \
      -H 'Content-Type: application/json' \
      -d '{"Age":29.7,"SibSp":0,"Parch":0,"Fare":6.45,"Sex":"male","Embarked":"S","Pclass":3}' | jq

The server prints debug logs (raw payload and encoded_features) to help troubleshoot encoding mismatches.

## Run Streamlit UI
Start Streamlit (from repo root):
    streamlit run streamlit_app.py

Streamlit will send requests to the Flask server (check `FLASK_URL` at top of streamlit_app.py).

## Common debugging notes
- Feature order matters: the Flask endpoint reindexes to `models/feature_columns.json`. Ensure that file matches training dummies exactly (case-sensitive).
- If Sex_male shows `0` but you expected `1`, check:
  - raw payload received by server (server prints this)
  - normalization in predict/preprocess (lower/strip)
  - presence and exact name `Sex_male` in `models/feature_columns.json`
- If model predicts "did not survive" despite female input, model decision may be due to other features or an encoding/order mismatch. Use `predict_proba` output and the encoded features debug print to inspect.

## Re-train / regenerate schema
- Use `notebooks/titanic_end_to_end.ipynb` or run your training script to recreate `models/model.joblib` and `models/feature_columns.json`.
- Ensure you save `feature_columns = list(X.columns)` after the exact preprocessing used during training.

## Files to inspect when things go wrong
- models/feature_columns.json
- models/model.joblib
- predict.py (or app/app.py) — preprocessing and reindexing
- streamlit_app.py — payload being sent

## Quick tips
- Always run Flask and Streamlit from the project root so relative paths resolve.
- Use the debug prints in the Flask server to confirm the encoded features the model receives.
- To compare your sample to training distribution, load `data/train.csv` and compute means for survivors vs non-survivors.

If you want, I can:
- regenerate a stricter predict.py that validates inputs and fails with clear messages,
- create a small `test_predict.py` script to exercise the endpoint and print debug info,
- or inspect your current `models/feature_columns.json` and point out mismatches.
