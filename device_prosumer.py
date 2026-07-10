"""
Description: Contains Device Prosumer class for handling device events and status updates.
This class is responsible for processing incoming messages related to device control and status,
and managing the corresponding processes for each device.
"""
import multiprocessing
import json
from beartype import beartype
from rupert_prosumer import RupertProsumer
from tuya import TuyaDeviceController

class RupertDeviceProsumer(RupertProsumer):
	"""
		Description: Device Prosumer class.
		Responsible for:
			1. Basic constructor for connecting/starting
			2. Initiates Kafka cosumer
			3. Contains method to push to Kafka as producer
	"""
	@beartype
	def __init__(self, config_file: str) -> None:
		super().__init__(config_file=config_file)
		self.controllers = {}

	@beartype
	def process_event(self, consumer_message) -> None:
		"""
			Description: Initiats events for the requested light
			Responsible for:
				1. Converts the messages value to dictionary
				2. Runs the light event as a daemon thread
			Requires:
				consumer_message
		"""
		try:
			control_dictionary = json.loads(consumer_message.value().decode("utf-8"))
		except (json.JSONDecodeError, UnicodeDecodeError, AttributeError) as e:
			self.logger.error(f"Error decoding message: {e}")
			return
		self.logger.info(f"rcv: {control_dictionary}")
		try:
			event_type = control_dictionary['event_type']
			name = control_dictionary['name']
		except KeyError as e:
			self.logger.error(f"Missing key in control dictionary: {e}")
			return
		if event_type == 'control':
			try:
				# Do we already process controller for the device?
				if name in self.controllers:
					self.logger.info(f"Found process for: {name}")
					# Is the process still running? Terminate if it is.
					if self.controllers[name].is_alive():
						self.logger.info(f"Killing process for: {name}")
						self.controllers[name].terminate()
				# Start new Process
				self.logger.info(f"Setting process controller for: {name}")
				device_controller = TuyaDeviceController(name)
				self.logger.info(f"Configuring new process for: {name}")
				new_processes = multiprocessing.Process(target=device_controller.run,
								args=(control_dictionary, ))
				self.logger.info(f"Starting new process for: {name}")
				new_processes.start()
				self.controllers[name] = new_processes
				self.logger.info(f"Started process for: {name}")
			except (OSError, ValueError, TypeError) as e:
				self.logger.error(f"Error in process management: {e}")
		elif event_type == 'status':
			pass
		else:
			self.logger.warning("Unknown Event Type")
