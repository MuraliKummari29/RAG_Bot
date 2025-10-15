#!/bin/bash

# Manual Container App Job Creation Script
# This script creates the job directly using Azure CLI

set -e

echo "🔧 Creating Container App Job manually..."

# Set variables (update these with your values)
RESOURCE_GROUP="your-resource-group"
LOCATION="eastus"
ENVIRONMENT_NAME="your-environment"
JOB_NAME="pipeline-job"
CONTAINER_IMAGE="your-registry.azurecr.io/backend:latest"

# Check if user is logged in
if ! az account show &> /dev/null; then
    echo "🔐 Please log in to Azure first:"
    az login
fi

echo "📋 Current subscription:"
az account show --query "{Name:name, SubscriptionId:id}" --output table

# Create the Container App Job
echo "🚀 Creating Container App Job..."
az containerapp job create \
    --name $JOB_NAME \
    --resource-group $RESOURCE_GROUP \
    --environment $ENVIRONMENT_NAME \
    --trigger-type "Schedule" \
    --replica-timeout 3600 \
    --image $CONTAINER_IMAGE \
    --cpu "0.5" \
    --memory "1Gi" \
    --cron-expression "20 20 * * *" \
    --parallelism 1 \
    --replica-completion-count 1

echo "✅ Job created successfully!"
echo ""
echo "📋 Job details:"
az containerapp job show --name $JOB_NAME --resource-group $RESOURCE_GROUP --output table

echo ""
echo "🔍 To monitor job executions:"
echo "az containerapp job execution list --name $JOB_NAME --resource-group $RESOURCE_GROUP --output table"
