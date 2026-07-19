"""
Description: Module for Tuya Devices.
"""
import colorsys
import json
from beartype import beartype
import tinytuya
from loguru import logger

DEVICE_CONTROL_EXCEPTIONS = (
	AttributeError,
	TypeError,
	ValueError,
	ConnectionError,
	TimeoutError,
	OSError,
	RuntimeError,
)

STATUS_UPDATE_EXCEPTIONS = (
	AttributeError,
	TypeError,
	ValueError,
	ConnectionError,
	TimeoutError,
	OSError,
	RuntimeError,
)

class TuyaDeviceController():
	"""
		Determines device type and passes to correct class based of string name.
		Supports:
			- Outlet
			- Light
	"""
	@beartype
	def __init__(self, name: str, log: object = logger) -> None:
		""" Construct """
		self.logger = log
		# Locate device settings
		with open("cfg/tuyaDevices.json", 'r', encoding='utf-8') as devices_file:
			devices_json = devices_file.read()
		devices = json.loads(devices_json)
		self.name = name

		# Setup devie to control
		self.device = None
		if name.endswith("Light"):
			self.device = Bulb(name, devices[name])
		elif name.endswith("Outlet"):
			self.device = Outlet(name, devices[name])
		else:
			self.logger.warning(f"{name}: Unknown device type")

	@beartype
	def exit(self) -> None:
		"""
		Exit function
		"""
		self.logger.info(f"Exiting {self.name} controller")

	@beartype
	def run(self, control_dictionary: dict) -> None:
		"""
		Pass control dictionary to device to handle.
		"""
		self.logger.info(f"  - Running: {control_dictionary}")
		try:
			self.device.set_status(control_dictionary)
		except DEVICE_CONTROL_EXCEPTIONS:
			self.logger.exception(f"Unhandled exception while running control on {self.name}")
			raise

class Bulb():
	"""
		Parent class for all devices.
		Supports:
			- On
			- Off
			- Flip
			- Color
			- Brightness
	"""
	@beartype
	def __init__(self, name: str, settings: dict, log: object = logger) -> None:
		""" Construct """
		self.settings = settings
		self.logger = log
		self.tiny_tuya = tinytuya.BulbDevice(self.settings['id'],
																				self.settings['ip'],
																				self.settings['key']
																				)
		self.tiny_tuya.set_version(float(self.settings['version']))
		self.tiny_tuya.set_socketPersistent(True)
		self.tiny_tuya.set_socketRetryLimit(1)
		self.name = name

	@beartype
	def brightness(self, brightness_level: int) -> None:
		"""
		Set brightness level. Requires:
			brightness_level = number indicating brightness level
		"""
		self.logger.info(f"  - brightness to {brightness_level} on {self.name}")
		self.tiny_tuya.set_brightness_percentage(brightness_level)

	@beartype
	def color_hsv(self, hue: int, saturation: int, value: int) -> None:
		"""
		Set color using RGB
			red = number value for level of red
			green = number value for level of green
			blue = number value for level of blue
		"""
		self.logger.info(f"  - HSV: {hue} {saturation} {value} on {self.name}")
		self.tiny_tuya.set_hsv(hue, saturation, value)

	# Leaving this for now, however it really should not be used.
	@beartype
	def color_rgb(self, red: int, green: int, blue: int) -> None:
		"""
		Set color using RGB
			red = number value for level of red
			green = number value for level of green
			blue = number value for level of blue
		"""
		self.logger.info(f"  - RGB: {red} {green} {blue} on {self.name}")
		self.tiny_tuya.set_colour(red, green, blue)

	@beartype
	def flip(self) -> None:
		"""Quickly flip a light on and off"""
		status = self.tiny_tuya.status()
		switch_state = status['dps']['20']
		self.on_off(not switch_state)

	@beartype
	def get_status(self) -> dict:
		"""
		Get the current status of the light.
		Returns a dictionary with the current status of the light.
		"""
		try:
			status = self.tiny_tuya.status()
			return status
		except KeyError as e:
			self.logger.error(f"KeyError while getting status on {self.name}: {e}")
			raise
		except STATUS_UPDATE_EXCEPTIONS:
			self.logger.exception(f"Unhandled exception while getting status on {self.name}")
			raise

	@beartype
	def on_off(self, power: bool) -> None:
		"""
		Power on or off a light. Requires:
			power = boolean value for on (True) or off (False)
		"""
		if power:
			self.logger.info(f"  - Turning on {self.name}")
			self.tiny_tuya.turn_on()
		else:
			self.logger.info(f"  - Turning off {self.name}")
			status = self.tiny_tuya.turn_off()
			self.logger.info(f"  - Status: {status}")

	@beartype
	def set_status(self, control_dictionary: dict) -> None:
		"""
		Set bulb state from a control dictionary.

		Required key:
			on_off:
				- True: turn on, then apply color/brightness options
				- False: turn off (other keys are ignored)
				- None: flip current power state

		Optional keys (used when on_off is True):
			hue, saturation, value:
				Set HSV color directly.
			red, green, blue:
				Alternative to HSV; converted internally to HSV.
			brightness_level:
				Set brightness percentage.
			colour_temp:
				Set color temperature percentage.
			brightness_level + colour_temp:
				Set white mode using both values.
		"""
		self.logger.info(f"  - set: {control_dictionary} for {self.name}")
		try:
			self.__set_status(control_dictionary)
		except KeyError as e:
			self.logger.error(f"KeyError: {e}")
			self.logger.info("If at first you don't succeed try again")
			self._reset_device()
			try:
				self.__set_status(control_dictionary)
			except KeyError as retry_key_error:
				self.logger.error(f"KeyError on retry: {retry_key_error}")
				raise
			except STATUS_UPDATE_EXCEPTIONS:
				self.logger.exception(f"Unhandled exception while retrying status update on {self.name}")
				raise
		except STATUS_UPDATE_EXCEPTIONS:
			self.logger.exception(f"Unhandled exception while setting status on {self.name}")
			raise

	@beartype
	def _reset_device(self) -> None:
		self.tiny_tuya = tinytuya.BulbDevice(self.settings['id'],
											 self.settings['ip'],
											 self.settings['key'])
		self.tiny_tuya.set_version(float(self.settings['version']))
		self.tiny_tuya.set_socketPersistent(True)
		self.tiny_tuya.set_socketRetryLimit(1)

	@beartype
	def temperature(self, temperature: int) -> None:
		"""
		Set color temperature. Requires:
			temperature = number indicating color temperature
		"""
		self.logger.info(f"  - temperature to {temperature} on {self.name}")
		self.tiny_tuya.set_colourtemp_percentage(temperature)

	@beartype
	def white(self, brightness: int, temperature: int) -> None:
		"""
		Set white brightness and color temperature. Requires:
			brightness = number indicating brightness level
			temperature = number indicating color temperature
		"""
		self.logger.info(f"  - white to {brightness}/{temperature} on {self.name}")
		self.tiny_tuya.set_white_percentage(brightness, temperature)

## Private Classes

	@beartype
	def _handle_color_and_brightness(self, control_dictionary: dict) -> None:
	# If light is powered on
		if bool(f"{control_dictionary['on_off']}"): # Convert to boolean, however also accept as boolean.:
			if all(key in control_dictionary for key in ('hue', 'saturation', 'value')): # If setting color
				self.color_hsv(control_dictionary['hue'],
											control_dictionary['saturation'],
											control_dictionary['value']
											)
			if all(key in control_dictionary for key in ('brightness_level', 'colour_temp')):
				self.white(control_dictionary['brightness_level'], control_dictionary['colour_temp'])
			elif 'brightness_level' in control_dictionary:
				self.logger.info(
					f"  - Setting brightness to {control_dictionary['brightness_level']} on {self.name}"
				)
				self.brightness(control_dictionary['brightness_level'])
			elif 'colour_temp' in control_dictionary :
				self.logger.info(
					f"  - Setting colour temperature to {control_dictionary['colour_temp']} on {self.name}"
				)
				self.temperature(control_dictionary['colour_temp'])

	@beartype
	def __set_status(self, control_dictionary: dict) -> None:

		# If we find RGB convert to HSV
		if all(key in control_dictionary for key in ('red', 'green', 'blue')):
			# Calculate HSV values
			control_dictionary['hue'], control_dictionary['saturation'], control_dictionary['value'] = (
				colorsys.rgb_to_hsv(control_dictionary['red']/255.0,
														control_dictionary['green']/255.0,
														control_dictionary['blue']/255.0
				)
			)
			# Remove red, green, blue
			del control_dictionary['red'], control_dictionary['green'], control_dictionary['blue']

		if control_dictionary['on_off'] is None: # If value is None Flip from current status
			self.flip()
		else:
			self.on_off(control_dictionary['on_off'])
			self._handle_color_and_brightness(control_dictionary)

class Outlet():
	"""
		Handles outlet devices.
		Supports:
			- On
			- Off
			- Flip
	"""
	@beartype
	def __init__(self, name: str, settings: dict) -> None:
		""" Construct """
		self.settings = settings
		self.tiny_tuya = tinytuya.OutletDevice(settings['id'], settings['ip'], settings['key'])
		self.tiny_tuya.set_version(float(settings['version']))
		self.name = name

	@beartype
	def get_status(self) -> dict:
		"""
		Get the current status of the outlet.
		Returns a dictionary with the current status of the outlet.
		"""
		return self.tiny_tuya.status()

	@beartype
	def flip(self) -> None:
		"""Quickly flip a light on and off"""
		status = self.tiny_tuya.status()
		switch_state = status['dps']['1']
		self.tiny_tuya.set_status(not switch_state)

	@beartype
	def on_off(self, power: bool) -> None:
		"""
		Power on or off a light. Requires:
			power = boolean value for on (True) or off (False)
		"""
		if bool(f"{power}"):
			self.tiny_tuya.turn_on()
		else:
			self.tiny_tuya.turn_off()

	@beartype
	def set_status(self, control_dictionary: dict) -> None:
		"""
		Set the status of a light. Requires:
			power = boolean value for on (True), off (False), None (Flip)
		"""
		if control_dictionary['on_off'] is None:
			self.flip()
		else:
			self.on_off(control_dictionary['on_off'])
