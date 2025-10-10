 #app.py
from crypt import methods
from flask import Flask, app, request, jsonify
import joblib
import numpy as np
import os

MODEL_PATH = os.environ.get('MODEL_PATH','models/model.joblib')
model = joblib.load(MODEL_PATH)

app = Flask(__name__)

#@app.route('/predict', methods=['POST']) # type: ignore
def predict():
    data = request.json or {}
    #Expect keys: amount , hour , is_foreign . Provide defaults if missing .
    amount = float(data.get('amount', 50.0))
    hour = int(data.get('hour',12))
    is_foreign = 1 if data.get('is_foreign', False) else 0

    X = np.array([[amount, hour, is_foreign]])
    pred = model.predict(X)[0]
    suspicious = (pred  == -1)
    return jsonify({'suspicious':suspicious, 'raw': int(pred)})

def health():
    return jsonify({'ok': True})

if __name__ =='_main_':
    app.run(host='0.0.0', port=int(os.environ.get('PORT', 5000)))

