#// train_model.py_compile//
import py_compile
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import os

from sklearn.preprocessing import scale

#Create simple mock dataset of transactions 
np.random.seed(42)
n = 500
amounts = np.concatenate([
    np.random.normal(loc=50, scale=20, size=int(n*0.95)), #normal 
    np.random.normal(loc=2000, scale=500, size=int(n*0.05)), # anomalies
])
hours = np.random.randint(0, 24, size=n)
is_foreign = np.random.binomial(1, 0.05, size=n)

df = pd.DataFrame({
    'amount': amounts,
    'hour': hours,
    'is_foreign':is_foreign
})

features = df[['amount', 'hour', 'is_foreign']]

model = IsolationForest(contamination=0.05, random_state=42)
model.fit(features)

os.makedirs('models', exist_ok=True)
joblib.dump(model, 'models/model.joblib')
print("Saved model to models/model.joblib")