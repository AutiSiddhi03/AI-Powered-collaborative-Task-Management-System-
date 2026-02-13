import pandas as pd
import joblib
import os
from sklearn.ensemble import RandomForestClassifier

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, "training/dataset/risk_training_data.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models_ml/risk_model.pkl")

df = pd.read_csv(DATA_PATH)

X = df[["days_left", "priority_num", "user_delay_rate"]]
y = df["risk_label"]

model = RandomForestClassifier(n_estimators=100)
model.fit(X, y)

joblib.dump(model, MODEL_PATH)

print("✅ Risk model trained and saved.")
