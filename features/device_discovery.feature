Feature: Device Discovery

	Scenario: Discover Tuya devices on the network
		Given the Tuya device discovery service is running
		When a discovery request is sent
		Then the service should return a list of available Tuya devices
