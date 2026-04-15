import os
import joblib
import pandas as pd
import numpy as np
import random
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest

class IsolationScoreAdder(BaseEstimator, TransformerMixin):
    def __init__(self):
        self.iso = IsolationForest(contamination=0.0017, random_state=42)

    def fit(self, X, y=None):
        self.iso.fit(X)
        return self

    def transform(self, X):
        X = X.copy()
        X["anomaly_score"] = self.iso.decision_function(X)
        return X

# Explicitly register the class in __main__ so joblib finds it when running via uvicorn
import __main__
__main__.IsolationScoreAdder = IsolationScoreAdder

# FastAPI App Initialization
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

# Global variables to store model and data
MODEL = None
DATA_FRAUD = None
DATA_VALID = None
TRANSACTION_COUNTER = 100000
SCALER = None

def load_resources():
    globals()['MODEL'] = joblib.load('fraud_model.pkl')
    print("Model loaded successfully.")
    
    print("Loading dataset...")
    df = pd.read_csv('creditcard.csv')
    
    # Fit scaler on the full dataset's Amount
    globals()['SCALER'] = StandardScaler()
    globals()['SCALER'].fit(df[['Amount']])
    
    # We drop the actual class from our sample, but we separate them first
    globals()['DATA_FRAUD'] = df[df['Class'] == 1].drop(columns=['Class'])
    # Take a sample of valid transactions to keep memory usage low
    globals()['DATA_VALID'] = df[df['Class'] == 0].sample(n=10000, random_state=42).drop(columns=['Class'])
    print("Dataset loaded successfully.")

# Route: Serve the HTML Dashboard
@app.get('/', response_class=HTMLResponse)
def dashboard():
    with open('templates/index.html', 'r') as f:
        return f.read()

# Route: API to get a new batch of simulated live transactions
@app.get('/api/stream')
def stream_transactions():
    global TRANSACTION_COUNTER
    
    # Decide how many transactions to stream in this batch (1 to 3)
    num_transactions = random.randint(1, 3)
    
    # 20% chance to inject a fraudulent transaction in this batch
    include_fraud = random.random() < 0.2
    
    transactions = []
    
    for _ in range(num_transactions):
        TRANSACTION_COUNTER += 1
        
        # Decide if this specific one is fraud (if flag is set and we haven't added one yet)
        if include_fraud:
            # Pick a random fraud row
            row = DATA_FRAUD.sample(1)
            include_fraud = False # only one fraud per batch
        else:
            # Pick a random valid row
            row = DATA_VALID.sample(1)
            
        # Preprocess row exactly as model expects
        row_pred = row.copy()
        if SCALER is not None:
            row_pred['Amount'] = SCALER.transform(row_pred[['Amount']])
        row_pred['hour'] = (row_pred['Time'] // 3600) % 24
        row_pred = row_pred.drop(columns=['Time'])

        # Predict using the model
        prediction = MODEL.predict(row_pred)[0]
        # XGBoost output is typically 0 or 1.
        
        # We can also get probability if the pipeline supports it
        try:
            probability = MODEL.predict_proba(row_pred)[0][1]
        except:
            probability = float(prediction)
            
        # Format for frontend
        trx_data = {
            "trx_id": f"TRX-{TRANSACTION_COUNTER}",
            "amount": f"${row['Amount'].values[0]:.2f}",
            "time_seconds": int(row['Time'].values[0]),
            "risk_score": float(probability),
            "is_fraud": bool(prediction == 1),
            # Send a couple of PCA features for the UI to look "hacky" and technical
            "v1": float(row['V1'].values[0]),
            "v2": float(row['V2'].values[0]),
            "v3": float(row['V3'].values[0])
        }
        transactions.append(trx_data)
        
    return {"transactions": transactions}

@app.on_event("startup")
def startup_event():
    load_resources()

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
