@description('Name of the container app job')
param name string

@description('Location for all resources')
param location string = resourceGroup().location

@description('Tags to apply to all resources')
param tags object = {}

@description('Container Apps Environment ID')
param containerAppsEnvironmentId string

@description('Container Registry Name')
param containerRegistryName string

@description('Container Registry Host Suffix')
param containerRegistryHostSuffix string = 'azurecr.io'

@description('User Assigned Identity ID')
param userIdentityId string

@description('Container Image')
param image string

@description('CPU cores for the job')
param cpu string = '0.5'

@description('Memory for the job')
param memory string = '1Gi'

@description('Cron expression for job scheduling')
param cronExpression string = '0 2 * * *' // Daily at 2:00 AM UTC

@description('Job timeout in seconds')
param jobTimeout int = 3600

@description('Parallelism - number of job instances to run')
param parallelism int = 1

@description('Completions - number of successful completions required')
param completions int = 1

@description('Environment variables for the job')
param environmentVariables array = []

@description('Secrets for the job')
param secrets array = []


// Create the Container App Job
resource containerAppJob 'Microsoft.App/jobs@2023-05-02-preview' = {
  name: name
  location: location
  tags: tags
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${userIdentityId}': {}
    }
  }
  properties: {
    environmentId: containerAppsEnvironmentId
    configuration: {
      triggerType: 'Schedule'
      scheduleTriggerConfig: {
        cronExpression: cronExpression
        parallelism: parallelism
        replicaCompletionCount: completions
      }
      replicaTimeout: jobTimeout
      secrets: secrets
      registries: [
        {
          server: '${containerRegistryName}.${containerRegistryHostSuffix}'
          identity: userIdentityId
        }
      ]
    }
    template: {
      containers: [
        {
          image: image
          name: 'pipeline-job'
          resources: {
            cpu: json(cpu)
            memory: memory
          }
          env: environmentVariables
        }
      ]
      initContainers: []
    }
  }
}

output name string = containerAppJob.name
output id string = containerAppJob.id
