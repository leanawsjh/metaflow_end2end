#!/bin/bash
set -e

# Get Project ID from argument or configuration
PROJECT_ID=$1
if [ -z "$PROJECT_ID" ]; then
    PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
fi

if [ -z "$PROJECT_ID" ] || [ "$PROJECT_ID" == "(unset)" ]; then
    echo "Error: GCP Project ID is not set."
    echo "Usage: ./scripts/fix_permissions.sh [PROJECT_ID]"
    exit 1
fi

echo "Fixing IAM permissions for Project ID: $PROJECT_ID"

# Get Project Number
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format="value(projectNumber)")
SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"

echo "Granting permissions to Default Compute Service Account: $SA..."

# Grant Storage Object Viewer (to read source code from staging bucket)
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:${SA}" \
    --role="roles/storage.objectViewer"

# Grant Artifact Registry Writer (to push images)
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:${SA}" \
    --role="roles/artifactregistry.writer"

# Grant Cloud Build Builder (to execute builds)
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:${SA}" \
    --role="roles/cloudbuild.builds.builder"

echo "Permissions granted successfully!"
