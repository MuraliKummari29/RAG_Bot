metadata description = 'Creates network isolation resources for private endpoints.'

param location string = resourceGroup().location
param tags object = {}
param vnetName string
param deploymentTarget string
param useVpnGateway bool = false
param vpnGatewayName string = ''
param dnsResolverName string = ''

// Create a virtual network for network isolation
resource virtualNetwork 'Microsoft.Network/virtualNetworks@2023-05-01' = {
  name: vnetName
  location: location
  tags: tags
  properties: {
    addressSpace: {
      addressPrefixes: [
        '10.0.0.0/16'
      ]
    }
    subnets: [
      {
        name: 'default'
        properties: {
          addressPrefix: '10.0.1.0/24'
        }
      }
    ]
  }
}

// Output the subnet ID for use by other resources
output appSubnetId string = virtualNetwork.properties.subnets[0].id
output backendSubnetId string = virtualNetwork.properties.subnets[0].id
output vnetName string = virtualNetwork.name
output virtualNetworkGatewayId string = ''
