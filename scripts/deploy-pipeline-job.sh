#!/bin/bash

# Deploy Pipeline Job to Azure Container Apps
# This script deploys the scheduled pipeline job to Azure Container Apps

set -e

echo "🚀 Deploying Pipeline Job to Azure Container Apps..."

# Check if azd is installed
if ! command -v azd &> /dev/null; then
    echo " Azure Developer CLI (azd) is not installed. Please install it first."
    echo "   Visit: https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/install-azd"
    exit 1
fi

# Check if user is logged in
if ! azd auth show &> /dev/null; then
    echo " Please log in to Azure first:"
    azd auth login
fi

# Set deployment target to containerapps
echo " Setting deployment target to containerapps..."
azd env set DEPLOYMENT_TARGET containerapps

# Deploy the infrastructure and job
echo "  Deploying infrastructure and pipeline job..."
azd up

echo " Pipeline job deployment completed!"
echo ""
echo " Next steps:"
echo "1. The job is scheduled to run daily at 2:00 AM UTC"
echo "2. You can monitor job executions in the Azure Portal"
echo "3. To change the schedule, update the cronExpression in infra/main.bicep"
echo "4. To view job logs, use: az containerapp job execution list --name <job-name> --resource-group <resource-group>"
echo ""
echo "🔍 To check job status:"
echo "az containerapp job show --name <job-name> --resource-group <resource-group>"
