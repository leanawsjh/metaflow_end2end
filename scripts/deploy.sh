#!/bin/bash
set -e

SERVICE_NAME="wine-classifier"
REGION="us-central1"

# Get Project ID from argument or configuration
PROJECT_ID=$1
if [ -z "$PROJECT_ID" ]; then
    PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
fi

if [ -z "$PROJECT_ID" ] || [ "$PROJECT_ID" == "(unset)" ]; then
    echo "Error: GCP Project ID is not set."
    echo "Usage: ./scripts/deploy.sh [PROJECT_ID]"
    exit 1
fi

echo "Deploying $SERVICE_NAME to Cloud Run in $REGION (Project: $PROJECT_ID)..."

# Deploy from source (uses Dockerfile if present)
# Deploy from source (uses Dockerfile if present)
# Ensure BUCKET_NAME is available
if [ -f .env ]; then
    export $(cat .env | xargs)
fi

if [ -z "$BUCKET_NAME" ]; then
    echo "Error: BUCKET_NAME not set in .env"
    exit 1
fi

gcloud run deploy $SERVICE_NAME \
    --source . \
    --region $REGION \
    --project "$PROJECT_ID" \
    --set-env-vars BUCKET_NAME="$BUCKET_NAME" \
    --allow-unauthenticated

echo "Deployment complete!"
