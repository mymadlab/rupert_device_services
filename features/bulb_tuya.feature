Feature: Controll a tuya bulb device

	Scenario: Turn on a tuya bulb
		Given a tuya bulb device is set up and connected
		When I send a command to turn on the bulb
		Then the bulb should turn on
	
	Scenario: Turn off a tuya bulb
		Given a tuya bulb device is set up and connected
		When I send a command to turn off the bulb
		Then the bulb should turn off
	
	Scenario: Adjust brightness of a tuya bulb
		Given a tuya bulb device is set up and connected
		When I send a command to set the brightness to a specific level
		Then the bulb should adjust its brightness to that level
	
	Scenario: Change color of a tuya bulb
		Given a tuya bulb device is set up and connected
		When I send a command to change the color to a specific RGB value
		Then the bulb should change its color to that RGB valueß
