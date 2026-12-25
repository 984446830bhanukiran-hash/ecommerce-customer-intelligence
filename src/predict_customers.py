
import joblib
import pandas as pd
from pathlib import Path

# Find project folder
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"

# Load saved models
scaler = joblib.load(MODEL_DIR / "scaler.pkl")
kmeans = joblib.load(MODEL_DIR / "kmeans_model.pkl")

# Sample customer data
new_customer = pd.DataFrame({
    "Recency": [30],
    "Frequency": [10],
    "Monetary": [1500]
})

customer_scaled = pd.DataFrame(
    scaler.transform(new_customer),
    columns=new_customer.columns
)
prediction = kmeans.predict(customer_scaled)

print("Predicted Customer Cluster:", prediction[0])