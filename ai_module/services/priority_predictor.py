import os
import joblib
import numpy as np
from ai_module.utils.feature_builder import build_priority_text, days_until_due

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models_ml/priority_model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "models_ml/vectorizer.pkl")

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

def predict_priority(title, description, due_date):
    text = build_priority_text(title, description)
    text_vector = vectorizer.transform([text]).toarray()

    days_left = days_until_due(due_date)
    features = np.append(text_vector, [[days_left]], axis=1)

    prediction = model.predict(features)[0]
    return prediction.upper()


