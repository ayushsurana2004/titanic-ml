# streamlit_app.py
import streamlit as st
import requests
import json

# --- Config ---
FLASK_URL = "http://127.0.0.1:5001/predict"  # change port if you used a different one

st.set_page_config(page_title="Titanic Survival Predictor", layout="centered")

st.title("Titanic Survival Predictor")
st.write("Enter passenger details and click **Predict** to get the model's prediction.")

with st.form("passenger_form"):
    age = st.number_input("Age", min_value=0.0, max_value=120.0, value=29.7, step=0.1)
    sibsp = st.number_input("Siblings/Spouses aboard (SibSp)", min_value=0, max_value=10, value=0, step=1)
    parch = st.number_input("Parents/Children aboard (Parch)", min_value=0, max_value=10, value=0, step=1)
    fare = st.number_input("Fare", min_value=0.0, max_value=1000.0, value=14.45, step=0.1)
    sex = st.selectbox("Sex", options=["male", "female"], index=0)
    embarked = st.selectbox("Embarked", options=["S", "C", "Q"], index=0)
    pclass = st.selectbox("Pclass (ticket class)", options=[1, 2, 3], index=2)
    submit = st.form_submit_button("Predict")

if submit:
    payload = {
        "Age": float(age),
        "SibSp": int(sibsp),
        "Parch": int(parch),
        "Fare": float(fare),
        "Sex": sex,
        "Embarked": embarked,
        "Pclass": int(pclass)
    }

    try:
        with st.spinner("Sending request to model server..."):
            resp = requests.post(FLASK_URL, json=payload, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            pred = data.get("prediction")
            proba = data.get("probability_survived")
            if pred == 1:
                st.success(f"Model prediction: **Survived** — probability {proba:.2f}")
            else:
                st.info(f"Model prediction: **Did not survive** — probability {proba:.2f}")
            st.write("Raw response:", data)
        else:
            st.error(f"Server returned status {resp.status_code}: {resp.text}")
    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {e}")
