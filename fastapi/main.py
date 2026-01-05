from fastapi import FastAPI
from pydantic import BaseModel
import numpy as np
from sklearn.ensemble import IsolationForest

app = FastAPI()

# Dummy fraud detection model
model = IsolationForest(contamination=0.01)
data = np.random.normal(100, 20, (200, 2)).tolist() + [[1000, 5], [1200, 10], [1500, 2]]
model.fit(data)

class Transaction(BaseModel):
    amount: float
    time_diff: float

@app.post("/predict/")
def predict(transaction: Transaction):
    X = np.array([[transaction.amount, transaction.time_diff]])
    result = model.predict(X)
    status = "Anomaly" if result[0] == -1 else "Normal"
    return {"prediction": status}