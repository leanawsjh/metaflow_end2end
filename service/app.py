from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import asynccontextmanager
import mlflow.sklearn
import pandas as pd
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

# Define the input data model based on wine dataset features
class WineFeatures(BaseModel):
    alcohol: float
    malic_acid: float
    ash: float
    alcalinity_of_ash: float
    magnesium: float
    total_phenols: float
    flavanoids: float
    nonflavanoid_phenols: float
    proanthocyanins: float
    color_intensity: float
    hue: float
    od280_od315_of_diluted_wines: float
    proline: float

# Global model variable
model = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    try:
        # Download mlflow.db from GCS
        bucket_name_full = os.getenv("BUCKET_NAME")
        if bucket_name_full:
            print(f"Downloading mlflow.db from {bucket_name_full}...")
            from google.cloud import storage
            storage_client = storage.Client()
            bucket_name = bucket_name_full.replace("gs://", "")
            bucket = storage_client.bucket(bucket_name)
            blob = bucket.blob("mlflow.db")
            blob.download_to_filename("mlflow.db")
            print("mlflow.db downloaded.")
            
            # Set tracking URI to local sqlite file
            mlflow.set_tracking_uri("sqlite:///mlflow.db")
        
        # Load the latest version of the registered model
        model_name = "wine_classifier"
        model_uri = f"models:/{model_name}/latest"
        print(f"Loading model from {model_uri}...")
        model = mlflow.sklearn.load_model(model_uri)
        print("Model loaded successfully.")
    except Exception as e:
        print(f"Error loading model: {e}")
        # In a real app, we might want to fail hard here, or load a fallback
        pass
    yield

app = FastAPI(title="Wine Classifier API", description="Serves the Wine Classification Model", lifespan=lifespan)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Wine Classifier API. Visit /docs for Swagger UI", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/predict")
def predict(features: WineFeatures):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not initialized")
    
    try:
        # Convert features to pandas DataFrame
        data = pd.DataFrame([features.dict()])
        
        # Make prediction
        prediction = model.predict(data)
        
        return {
            "prediction": int(prediction[0]),
            "class_name": ["class_0", "class_1", "class_2"][int(prediction[0])]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
