#!/bin/bash
set -e

# Configuration
REGION="us-central1"

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "Error: gcloud CLI is not installed. Please install it first."
    exit 1
fi

# Get Project ID from argument or configuration
PROJECT_ID=$1
if [ -z "$PROJECT_ID" ]; then
    PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
fi

if [ -z "$PROJECT_ID" ] || [ "$PROJECT_ID" == "(unset)" ]; then
    echo "Error: GCP Project ID is not set."
    echo "Usage: ./scripts/setup_gcp.sh [PROJECT_ID]"
    exit 1
fi

BUCKET_NAME="gs://${PROJECT_ID}-metaflow-end2end"

echo "Setting up GCP resources for Project ID: $PROJECT_ID"

# 1. Enable APIs
echo "Enabling necessary APIs..."
gcloud services enable \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    cloudbuild.googleapis.com \
    --project "$PROJECT_ID"

# 2. Create GCS Bucket
if gcloud storage ls "$BUCKET_NAME" --project "$PROJECT_ID" &>/dev/null; then
    echo "Bucket $BUCKET_NAME already exists."
else
    echo "Creating bucket $BUCKET_NAME in $REGION..."
    gcloud storage buckets create "$BUCKET_NAME" --location="$REGION" --project "$PROJECT_ID"
fi

echo "Setup complete!"
