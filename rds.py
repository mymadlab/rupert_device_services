#!/usr/bin/env python3
""" Start rupert device services consumer"""

import sys
import os
from device_prosumer import RupertDeviceProsumer

if __name__ == '__main__': # Required to support multiprocessing
	config_path = os.environ.get('RUPERT_CONFIG_PATH')
	if not config_path:
		print("Error: RUPERT_CONFIG_PATH environment variable not set.")
		sys.exit(1)
	if len(sys.argv) < 2:
		print("Error: Missing listen argument.")
		sys.exit(1)
	topic = sys.argv[1]
	device_consumer = RupertDeviceProsumer(config_path)
	device_consumer.listen(topic)