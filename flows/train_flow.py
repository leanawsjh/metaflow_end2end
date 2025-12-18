from metaflow import FlowSpec, step, Parameter
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.datasets import load_wine
import mlflow
import pandas as pd
from dotenv import load_dotenv
import os

load_dotenv()

class TrainFlow(FlowSpec):
    """
    A Metaflow flow that trains a Random Forest model on the Wine dataset
    and tracks experiments using MLflow.
    """

    @step
    def start(self):
        """
        Load data and start MLflow run.
        """
        experiment_name = "wine_model_flow"
        bucket = os.getenv("BUCKET_NAME")

        # Configure SQLite backend
        db_url = "sqlite:///mlflow.db"
        print(f"Setting MLflow tracking URI to: {db_url}")
        mlflow.set_tracking_uri(db_url)
        
        # correct way to set artifact location is during experiment creation
        experiment = mlflow.get_experiment_by_name(experiment_name)
        if experiment is None:
            if bucket:
                artifact_uri = f"{bucket}/mlflow"
                print(f"Creating experiment {experiment_name} with artifact URI: {artifact_uri}")
                mlflow.create_experiment(experiment_name, artifact_location=artifact_uri)
            else:
                mlflow.create_experiment(experiment_name)
        
        mlflow.set_experiment(experiment_name)
        
        # Start MLflow run
        self.run = mlflow.start_run()
        self.run_id = self.run.info.run_id
        print(f"MLflow Run ID: {self.run_id}")

        # Load data
        self.wine = load_wine()
        self.X = self.wine.data
        self.y = self.wine.target
        
        self.next(self.split_data)
    
    @step
    def split_data(self):
        """
        Split data into train and test sets.
        """
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X, self.y, test_size=0.2, random_state=42
        )
        self.next(self.train_model)
    
    @step
    def train_model(self):
        """
        Train the model and log it to MLflow.
        """
        # Resume MLflow run
        with mlflow.start_run(run_id=self.run_id):
            # Train model
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
            self.model.fit(self.X_train, self.y_train)
            
            # Log model
            mlflow.sklearn.log_model(self.model, "model")
            print("Model trained and logged.")

        self.next(self.evaluate_model)
    
    @step
    def evaluate_model(self):
        """
        Evaluate model and log metrics.
        """
        # Resume MLflow run
        with mlflow.start_run(run_id=self.run_id):
            self.y_pred = self.model.predict(self.X_test)
            self.accuracy = accuracy_score(self.y_test, self.y_pred)
            
            # Log metrics
            mlflow.log_metric("accuracy", self.accuracy)
            print(f"Accuracy logged: {self.accuracy}")

        self.next(self.register_model)

    @step
    def register_model(self):
        """
        Register model if accuracy is above threshold.
        """
        if self.accuracy > 0.6:
            print(f"Accuracy {self.accuracy:.2f} > 0.6. Registering model.")
            model_uri = f"runs:/{self.run_id}/model"
            mlflow.register_model(model_uri, "wine_classifier")
        else:
            print(f"Accuracy {self.accuracy:.2f} < 0.6. Skipping registration.")
        
        self.next(self.end)
    
    @step
    def end(self):
        """
        End the flow and upload DB to GCS.
        """
        print("Model training completed successfully.")
        
        # Upload mlflow.db to GCS
        bucket_name_full = os.getenv("BUCKET_NAME")
        if bucket_name_full:
            # Strip gs:// prefix if present to get bucket name for storage client
            bucket_name = bucket_name_full.replace("gs://", "")
            print(f"Uploading mlflow.db to {bucket_name}...")
            
            from google.cloud import storage
            storage_client = storage.Client()
            bucket = storage_client.bucket(bucket_name.replace("gs://", ""))
            blob = bucket.blob("mlflow.db")
            blob.upload_from_filename("mlflow.db")
            print("mlflow.db uploaded successfully.")
        else:
            print("BUCKET_NAME not set. Skipping DB upload.")

if __name__ == "__main__":
    TrainFlow()

    