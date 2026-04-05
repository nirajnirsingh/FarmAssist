import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

data = pd.read_csv("Data-processed/Crop_recommendation.csv")
X = data.drop('label', axis=1)
y = data['label']

rf = RandomForestClassifier(random_state=42, n_estimators=100)
rf.fit(X, y)

pickle.dump(rf, open("models/RandomForest.pkl", "wb"))
print("✅ Model retrained and saved.")
