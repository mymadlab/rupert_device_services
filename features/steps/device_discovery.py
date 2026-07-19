# pylint: disable=missing-module-docstring,missing-function-docstring,not-callable
"""
Describe test cases
"""
from unittest.mock import MagicMock

from behave import given, then, when


BULB_DPS_KEYS = {
	'20', '21', '22', '23', '24', '25', '26', '27', '28', '29'
}

OUTLET_DPS_KEYS = {
	'1', '2', '3', '4', '5', '6', '7', '8', '9', '10'
}


def _extract_dps_keys(scan_entry):
	dps = scan_entry.get('dps', {})
	if isinstance(dps, dict):
		return {str(key) for key in dps.keys()}
	if isinstance(dps, list):
		return {str(key) for key in dps}
	return set()


def _infer_device_type(scan_entry):
	dps_keys = _extract_dps_keys(scan_entry)
	if dps_keys & BULB_DPS_KEYS:
		return 'bulb'
	if dps_keys & OUTLET_DPS_KEYS:
		return 'outlet'
	return 'unknown'


def _discover_tuya_devices(scan_function):
	raw_scan = scan_function(False, 50)
	discovered = []
	for key, scan_entry in raw_scan.items():
		device_info = dict(scan_entry)
		device_name = device_info.get('name', key)
		device_info['name'] = device_name
		device_info['type'] = _infer_device_type(device_info)
		discovered.append(device_info)
	return discovered


@given('the Tuya device discovery service is running')
def step_given_discovery_service_running(context):
	context.discovery_service_running = True
	context.mock_scan = MagicMock(
		return_value={
			'device-1': {
				'name': 'KitchenLight',
				'ip': '192.168.1.10',
				'id': 'abc123',
				'key': 'secret-key-1',
				'version': '3.3',
				'dps': {'20': True, '22': 200},
			},
			'device-2': {
				'name': 'CoffeeOutlet',
				'ip': '192.168.1.11',
				'id': 'def456',
				'key': 'secret-key-2',
				'version': '3.3',
				'dps': {'1': True},
			},
		}
	)


@when('a discovery request is sent')
def step_when_discovery_request_sent(context):
	assert context.discovery_service_running is True
	context.discovered_devices = _discover_tuya_devices(context.mock_scan)


@then('the service should return a list of available Tuya devices')
def step_then_service_returns_tuya_devices(context):
	context.mock_scan.assert_called_once_with(False, 50)
	assert isinstance(context.discovered_devices, list)
	assert len(context.discovered_devices) == 2
	assert all('name' in device for device in context.discovered_devices)
	assert any(device['type'] == 'bulb' for device in context.discovered_devices)
	assert any(device['type'] == 'outlet' for device in context.discovered_devices)