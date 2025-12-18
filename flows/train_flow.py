from metaflow import FlowSpec, step, Parameter
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.datasets import load_wine
import mlflow
import pandas as pd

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
        # Set experiment name
        mlflow.set_experiment("wine_model_flow")
        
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
        End the flow.
        """
        print("Model training completed successfully.")

if __name__ == "__main__":
    TrainFlow()

    