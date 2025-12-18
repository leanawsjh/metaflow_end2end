# End-to-End MLOps Pipeline with Metaflow, MLflow, and GCP

This project demonstrates a complete MLOps pipeline using **Metaflow** for orchestration, **MLflow** for experiment tracking and model registry, **FastAPI** for model serving, and **Google Cloud Platform (GCP)** for deployment.

## 🏗 Architecture

The current architecture uses a hybrid approach where training runs locally (managed by Metaflow), artifacts are synchronized to Google Cloud Storage (GCS), and the inference service runs on Google Cloud Run.

```mermaid
graph LR
    subgraph "Local Environment"
        Dev[Developer]
        Metaflow[Metaflow Training Flow]
        SQLite[(Local mlflow.db)]
    end

    subgraph "Google Cloud Platform"
        GCS[Cloud Storage (GCS)]
        CloudRun[Cloud Run Service]
        Users[End Users]
    end

    Dev -->|Run Flow| Metaflow
    Metaflow -->|Log Metrics/Params| SQLite
    Metaflow -->|Upload Model & DB| GCS
    
    CloudRun -->|Download DB & Model| GCS
    Users -->|HTTPS Request| CloudRun
```

## 🚀 Features
- **Orchestration**: Metaflow DAGs for reliable model training workflows.
- **Tracking**: MLflow for logging parameters, metrics, and artifacts.
- **Model Registry**: GCS-backed artifact storage with SQLite metadata sync.
- **Serving**: FastAPI application with auto-loading of the latest model.
- **Deployment**: One-click deployment to Google Cloud Run via Docker.

## 🛠 Prerequisites
- Python 3.9+ and [uv](https://github.com/astral-sh/uv) (recommended) or pip.
- [Google Cloud SDK (gcloud)](https://cloud.google.com/sdk/docs/install) installed and authenticated.
- Docker (optional, for local container testing).

## ⚡️ Quick Start

### 1. Setup
Clone the repo and install dependencies:
```bash
git clone https://github.com/leanawsjh/metaflow_end2end.git
cd metaflow_end2end
uv sync
```

Configure environment variables:
```bash
cp .env.example .env
# Edit .env and set your BUCKET_NAME=gs://your-unique-bucket-name
```

Authenticate with GCP for local execution:
```bash
gcloud auth application-default login
```

### 2. Train Model
Run the Metaflow pipeline. This will train a Random Forest model on the Wine dataset, log it to MLflow, and upload artifacts to GCS.
```bash
uv run python flows/train_flow.py run
```

### 3. Test Locally
Start the prediction API:
```bash
uv run python service/app.py
```

Run the inference script in another terminal:
```bash
uv run python scripts/inference.py
```

### 4. Deploy to GCP
Automated scripts are provided for deployment.

1.  **Setup Resources** (Create GCS bucket & enable APIs):
    ```bash
    chmod +x scripts/*.sh
    ./scripts/setup_gcp.sh <PROJECT_ID>
    ```

2.  **Fix Permissions** (Grant Cloud Build access):
    ```bash
    ./scripts/fix_permissions.sh <PROJECT_ID>
    ```

3.  **Deploy Application**:
    ```bash
    ./scripts/deploy.sh <PROJECT_ID>
    ```

## 🔮 Future Improvements
This project serves as a solid foundation. Here is how it can be evolved into an enterprise-grade solution:

### 1. Remote Metadata Store (Cloud SQL)
**Current**: SQLite file synced to GCS.
**Improvement**: Use **Google Cloud SQL (PostgreSQL)** as the MLflow backend.
-   **Why**: Enables concurrent runs, multiple users, and live model registry updates without file syncing.
-   **Architecture**: `MLFLOW_TRACKING_URI=postgresql://user:pass@cloud-sql-ip:5432/db`

### 2. CI/CD Pipeline
**Current**: Manual script execution (`./scripts/deploy.sh`).
**Improvement**: GitHub Actions pipeline.
-   **Why**: Automate testing and deployment on every push to `main`. Trigger training automatically when data changes.

### 3. Full Remote Orchestration
**Current**: Metaflow runs locally on your machine.
**Improvement**: Configure Metaflow to run steps on **AWS Batch** or **Kubernetes** (Google Kubernetes Engine).
-   **Why**: Scale vertical training capability (GPUs, high RAM) beyond local laptop limits.

### 4. Model Monitoring & Drift Detection
**Current**: `/health` endpoint checks if model loaded.
**Improvement**: Integrate tools like **Evidently AI** or **Arize**.
-   **Why**: Detect when data distribution changes (drift) and trigger retraining automatically.