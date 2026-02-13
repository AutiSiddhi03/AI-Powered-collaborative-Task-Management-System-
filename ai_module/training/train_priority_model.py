import pandas as pd
import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, "training/dataset/tasks_training_data.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models_ml/priority_model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "models_ml/vectorizer.pkl")

df = pd.read_csv(DATA_PATH)
df["text"] = df["title"] + " " + df["description"]

vectorizer = TfidfVectorizer()
X_text = vectorizer.fit_transform(df["text"])
X_text_df = pd.DataFrame(X_text.toarray())

# Add deadline feature
X = X_text_df.copy()
X["days_to_deadline"] = df["days_to_deadline"]

# 🔥 FIX: make all column names strings
X.columns = X.columns.astype(str)

y = df["priority"]

model = LogisticRegression(max_iter=200)
model.fit(X, y)

joblib.dump(model, MODEL_PATH)
joblib.dump(vectorizer, VECTORIZER_PATH)

print("✅ Priority model trained and saved.")
