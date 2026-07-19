# pylint: disable=missing-module-docstring,missing-function-docstring,not-callable
"""
Describe test cases
"""
from unittest.mock import MagicMock

from behave import given, then, when

from tuya import Outlet


@given('a tuya outlet device is set up and connected')
def step_given_tuya_outlet_is_setup_and_connected(context):
	# Construct without calling Outlet.__init__ so tests remain offline.
	context.outlet = Outlet.__new__(Outlet)
	context.outlet.name = "TestOutlet"
	context.outlet.tiny_tuya = MagicMock()


@when('I send a command to turn on the outlet')
def step_when_send_command_turn_on_outlet(context):
	context.outlet.on_off(True)


@then('the outlet should turn on')
def step_then_outlet_should_turn_on(context):
	context.outlet.tiny_tuya.turn_on.assert_called_once_with()


@when('I send a command to turn off the outlet')
def step_when_send_command_turn_off_outlet(context):
	context.outlet.on_off(False)


@then('the outlet should turn off')
def step_then_outlet_should_turn_off(context):
	context.outlet.tiny_tuya.turn_off.assert_called_once_with()