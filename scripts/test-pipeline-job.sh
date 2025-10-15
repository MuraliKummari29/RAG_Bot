#!/bin/bash

# Test Pipeline Job - Manual Execution
# This script manually triggers the pipeline job for immediate testing

set -e

echo "🧪 Testing Pipeline Job Execution..."

# Get resource group name from azd environment
RESOURCE_GROUP=$(azd env get-values --output json | jq -r '.AZURE_RESOURCE_GROUP' 2>/dev/null || echo "")

if [ -z "$RESOURCE_GROUP" ]; then
    echo "❌ Could not find resource group. Make sure you're in an azd environment."
    echo "   Run: azd env list"
    exit 1
fi

# Get job name (assuming standard naming convention)
JOB_NAME=$(az containerapp job list --resource-group $RESOURCE_GROUP --query "[?contains(name, 'pipeline-job')].name" -o tsv | head -1)

if [ -z "$JOB_NAME" ]; then
    echo "❌ Could not find pipeline job in resource group: $RESOURCE_GROUP"
    echo "   Available jobs:"
    az containerapp job list --resource-group $RESOURCE_GROUP --output table
    exit 1
fi

echo "📋 Job Details:"
echo "   Resource Group: $RESOURCE_GROUP"
echo "   Job Name: $JOB_NAME"
echo ""

# Trigger manual execution
echo "🚀 Triggering manual job execution..."
EXECUTION_NAME=$(az containerapp job start \
    --name $JOB_NAME \
    --resource-group $RESOURCE_GROUP \
    --query "name" -o tsv)

if [ $? -eq 0 ]; then
    echo "✅ Job execution started successfully!"
    echo "   Execution Name: $EXECUTION_NAME"
    echo ""
    echo "📊 Monitoring execution..."
    
    # Wait a moment for execution to start
    sleep 5
    
    # Show execution status
    echo "Current status:"
    az containerapp job execution show \
        --name $JOB_NAME \
        --resource-group $RESOURCE_GROUP \
        --job-execution-name $EXECUTION_NAME \
        --query "{Status: properties.status, StartTime: properties.startTime, EndTime: properties.endTime}" \
        --output table
    
    echo ""
    echo "🔍 To monitor logs in real-time:"
    echo "az containerapp job execution logs \\"
    echo "    --name $JOB_NAME \\"
    echo "    --resource-group $RESOURCE_GROUP \\"
    echo "    --job-execution-name $EXECUTION_NAME"
    
    echo ""
    echo "📋 To check execution history:"
    echo "az containerapp job execution list \\"
    echo "    --name $JOB_NAME \\"
    echo "    --resource-group $RESOURCE_GROUP \\"
    echo "    --output table"
else
    echo "❌ Failed to start job execution"
    exit 1
fi
