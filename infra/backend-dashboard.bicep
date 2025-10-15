metadata description = 'Creates a dashboard for the backend service.'

param name string
param location string = resourceGroup().location
param applicationInsightsName string
param tags object = {}

// Create a simple dashboard for the backend service
resource backendDashboard 'Microsoft.Portal/dashboards@2020-09-01-preview' = {
  name: name
  location: location
  tags: tags
  properties: {
    lenses: []
  }
}
