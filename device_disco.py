#!/usr/bin/env python3.11
""" Discover Tuya devices and save to JSON file. """
import json
import os
import tinytuya


# Tuya bulbs typically expose color/scene related DPS keys.
BULB_DPS_KEYS = {
	'20', '21', '22', '23', '24', '25', '26', '27', '28', '29'
}

# Tuya outlets typically expose switch/channel DPS keys.
OUTLET_DPS_KEYS = {
	'1', '2', '3', '4', '5', '6', '7', '8', '9', '10'
}


def _extract_dps_keys(scan_entry: dict) -> set[str]:
	"""Return DPS keys as strings from a scan result entry."""
	dps = scan_entry.get('dps', {})
	if isinstance(dps, dict):
		return {str(key) for key in dps.keys()}
	if isinstance(dps, list):
		return {str(key) for key in dps}
	return set()


def _infer_device_type(scan_entry: dict) -> str:
	"""Infer Tuya device type from available DPS keys."""
	dps_keys = _extract_dps_keys(scan_entry)
	device_type = 'unknown'
	if dps_keys & BULB_DPS_KEYS:
		device_type = 'bulb'
	elif dps_keys & OUTLET_DPS_KEYS:
		device_type = 'outlet'
	return device_type

os.chdir('cfg')

# Discover tinytuya devices
TEMPTUYA = tinytuya.deviceScan(False, 50)
devices = {}
for key in TEMPTUYA:
	device_info = dict(TEMPTUYA[key])
	device_name = device_info.get('name', key)
	device_info.pop('name', None)
	device_info['type'] = _infer_device_type(device_info)
	devices[device_name] = device_info

# Save devices
with open('tuyaDevices.json', 'w', encoding='utf-8') as file:
	json.dump(devices, file, indent=4)
