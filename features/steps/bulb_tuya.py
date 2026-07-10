# pylint: disable=missing-module-docstring,missing-function-docstring,not-callable
"""
Describe test cases
"""
from unittest.mock import MagicMock

from behave import given, then, when

from tuya import Bulb


@given('a tuya bulb device is set up and connected')
def step_given_tuya_bulb_is_setup_and_connected(context):
	# Construct without calling Bulb.__init__ so tests remain offline.
	context.bulb = Bulb.__new__(Bulb)
	context.bulb.name = "TestLight"
	context.bulb.logger = MagicMock()
	context.bulb.tiny_tuya = MagicMock()


@when('I send a command to turn on the bulb')
def step_when_send_command_turn_on(context):
	context.bulb.on_off(True)


@then('the bulb should turn on')
def step_then_bulb_should_turn_on(context):
	context.bulb.tiny_tuya.turn_on.assert_called_once_with()


@when('I send a command to turn off the bulb')
def step_when_send_command_turn_off(context):
	context.bulb.on_off(False)


@then('the bulb should turn off')
def step_then_bulb_should_turn_off(context):
	context.bulb.tiny_tuya.turn_off.assert_called_once_with()


@when('I send a command to set the brightness to a specific level')
def step_when_send_command_set_brightness(context):
	context.expected_brightness = 50
	context.bulb.brightness(context.expected_brightness)


@then('the bulb should adjust its brightness to that level')
def step_then_bulb_adjusts_brightness(context):
	context.bulb.tiny_tuya.set_brightness_percentage.assert_called_once_with(
		context.expected_brightness
	)


@when('I send a command to change the color to a specific RGB value')
def step_when_send_command_change_color(context):
	context.expected_rgb = (255, 0, 0)
	context.bulb.color_rgb(*context.expected_rgb)


@then('the bulb should change its color to that RGB valueß')
def step_then_bulb_changes_color(context):
	context.bulb.tiny_tuya.set_colour.assert_called_once_with(*context.expected_rgb)

