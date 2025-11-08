# app/app.py
import json
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, request, jsonify

app = Flask(__name__)

# --- Paths ---
MODEL_PATH = Path('../models/model.joblib')
SCHEMA_PATH = Path('../models/feature_columns.json')

# --- Load model and schema ---
model = joblib.load(MODEL_PATH)
with open(SCHEMA_PATH, 'r') as f:
    feature_columns = json.load(f)

# --- Default fallback values ---
DEFAULTS = {
    "Age": 29.7,
    "SibSp": 0,
    "Parch": 0,
    "Fare": 14.45,
    "Sex": "male",
    "Embarked": "S",
    "Pclass": 3
}


@app.route('/')
def index():
    return jsonify({
        "status": "ok",
        "message": "Model server running. POST JSON to /predict"
    })


@app.route('/predict', methods=['POST'])
def predict():
    # 1) Read and validate JSON
    data = request.get_json(force=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Expected a JSON object"}), 400

    # 2) Fill missing fields with defaults
    for k, v in DEFAULTS.items():
        if k not in data or data[k] is None:
            data[k] = v

    # 3) Convert to DataFrame
    df = pd.DataFrame([data])

    # 4) Ensure numeric columns are numeric
    for col in ['Age', 'SibSp', 'Parch', 'Fare', 'Pclass']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # 5) Normalize categorical values to exactly match training names:
    #    - Sex: training used 'male'/'female' (lowercase)
    #    - Embarked: training used 'S','C','Q' (uppercase)
    if 'Sex' in df.columns:
        df['Sex'] = df['Sex'].astype(str).str.strip().str.lower()
    if 'Embarked' in df.columns:
        df['Embarked'] = df['Embarked'].astype(str).str.strip().str.upper()
    if 'Pclass' in df.columns:
        # coerce to int (1/2/3); if NaN, fallback to default
        df['Pclass'] = pd.to_numeric(df['Pclass'], errors='coerce').fillna(DEFAULTS['Pclass']).astype(int)

    # DEBUG: show raw categorical values BEFORE dummies
    try:
        raw_cats = {k: df.iloc[0][k] for k in ['Sex', 'Embarked', 'Pclass'] if k in df.columns}
    except Exception:
        raw_cats = {}
    print("Raw categorical values BEFORE dummies:", raw_cats)

    # 6) Create dummy columns explicitly (deterministic 0/1 ints)
    # These names must exactly match those saved in feature_columns.json
    df['Sex_male'] = (df['Sex'] == 'male').astype(int) if 'Sex' in df.columns else 0
    df['Embarked_Q'] = (df['Embarked'] == 'Q').astype(int) if 'Embarked' in df.columns else 0
    df['Embarked_S'] = (df['Embarked'] == 'S').astype(int) if 'Embarked' in df.columns else 0
    df['Pclass_2'] = (df['Pclass'] == 2).astype(int) if 'Pclass' in df.columns else 0
    df['Pclass_3'] = (df['Pclass'] == 3).astype(int) if 'Pclass' in df.columns else 0

    # Optionally drop original categorical columns to keep only numeric features
    for c in ['Sex', 'Embarked', 'Pclass']:
        if c in df.columns:
            df = df.drop(columns=[c])

    # 7) Ensure model-expected columns exist and are ordered correctly
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0
    df = df[feature_columns]

    # DEBUG: show final model input
    print("\nIncoming data after preprocessing:")
    print(df.to_string(index=False))

    # 8) Predict
    try:
        proba = model.predict_proba(df)[:, 1][0]
        pred = int(model.predict(df)[0])
    except Exception as e:
        return jsonify({"error": "Model prediction failed", "detail": str(e)}), 500

    return jsonify({
        "prediction": pred,
        "probability_survived": round(float(proba), 4)
    })


if __name__ == '__main__':
    # change port if 5001 is occupied
    app.run(host='0.0.0.0', port=5001, debug=True)
