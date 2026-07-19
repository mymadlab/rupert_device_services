Feature: Controll a tuya outlet device

	Scenario: Turn on a tuya outlet
		Given a tuya outlet device is set up and connected
		When I send a command to turn on the outlet
		Then the outlet should turn on
	
	Scenario: Turn off a tuya outlet
		Given a tuya outlet device is set up and connected
		When I send a command to turn off the outlet
		Then the outlet should turn off
