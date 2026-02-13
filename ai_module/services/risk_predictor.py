import os
import joblib
from datetime import date
from ai_module.utils.feature_builder import days_until_due, priority_to_number

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models_ml/risk_model.pkl")

risk_model = joblib.load(MODEL_PATH)

def predict_delay_risk(task, user_delay_rate=0.3):
    days_left = days_until_due(task.due_date)

    features = [[
        days_left,
        priority_to_number(task.priority),
        user_delay_rate
    ]]

    prediction = risk_model.predict(features)[0]
    return prediction  # e.g. "LOW", "MEDIUM", "HIGH"
