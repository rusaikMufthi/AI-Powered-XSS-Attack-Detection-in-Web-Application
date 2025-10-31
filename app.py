import streamlit as st
import joblib
import os

# === Set page ===
st.set_page_config(page_title="XSS Detection (All Models)", layout="centered")
st.title("🛡️ XSS Payload Detector")
st.markdown("Compare different machine learning models for detecting malicious XSS payloads.")
# Sets title, layout, and intro text for the app.
# Gives a professional look with branding (🛡️ shield emoji for security).

# === Available models (must match filenames) ===
MODEL_DIR = "trained_models"
MODEL_NAMES = {
    "Logistic Regression": "LogReg.joblib",
    "Naive Bayes": "NaiveBayes.joblib",
    "Multilayer Perceptron (MLP)": "MLP.joblib",
    "Random Forest": "RandomForest.joblib",
    "XGBoost": "XGBoost.joblib"
}
# Defines the folder containing your saved trained models.
# Maps user-friendly names (e.g., “Logistic Regression”) to actual saved filenames.

# === Load models into memory ===
@st.cache_resource
def load_all_models():
    models = {}
    for display_name, filename in MODEL_NAMES.items():
        model_path = os.path.join(MODEL_DIR, filename)
        if os.path.exists(model_path):
            models[display_name] = joblib.load(model_path)
        else:
            st.warning(f"Model file not found: {filename}")
    return models

models = load_all_models()
# Loads all .joblib model files into memory when the app starts.
# Uses @st.cache_resource so models load once and stay cached → faster predictions.
# Shows a warning if a file is missing.

# === UI: Select model ===
selected_model_name = st.selectbox("📌 Select a Model", list(models.keys()))
model = models.get(selected_model_name)
# Dropdown lets user pick which ML model to test (LogReg, Naive Bayes, etc.).
# Retrieves the corresponding trained pipeline.

# === UI: Payload input ===
user_input = st.text_area("✍️ Enter XSS payload or input text:", height=100)
# Large text box for the user to paste or type payloads.
# Example: <script>alert(1)</script>.

if st.button("Detect XSS"):
    if not user_input.strip():
        st.warning("Please enter a payload to check.")
    elif model is None:
        st.error("Model not loaded. Please check the model files.")
    else:
        # Make prediction
        # Starts prediction when clicked
        # Checks:
        # If input is empty → shows warning.
        # If model is missing → shows error.
        # Otherwise → runs prediction.
        try:
            prediction = model.predict([user_input])[0]
            proba = model.predict_proba([user_input])[0][1] if hasattr(model, "predict_proba") else None
            # predict() → gives class (0 = safe, 1 = malicious).
            # predict_proba() → gives probability (confidence score).

            # Output
            if prediction == 1:
                st.error(f"⚠️ Malicious XSS Detected!")
                if proba is not None:
                    st.markdown(f"**Confidence it's malicious:** `{proba:.4f}`")
            else:
                st.success(f"✅ Input appears safe.")
                if proba is not None:
                    st.markdown(f"**Confidence it's safe:** `{1 - proba:.4f}`")
            # If malicious → shows red warning box.
            # If safe → shows green success box.
            # Displays confidence percentage.

        except Exception as e:
            st.error(f"Prediction failed: {e}")

# Footer
st.markdown("---")
st.caption("Built with by ❤️ Rusaick Mufthi") # Footer with a separator and credit.
