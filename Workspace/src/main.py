#!/usr/bin/env python3

import sys
import json
import configparser
import socket
import logging
from console import Console
from commands import Commands

# Configuration settings
CONFIG_FILE = 'src/utils/config.ini'
SIMVAR_FILE = 'src/utils/simvar.ini'
LOG_FILE = 'skt_client.log'

# Set up logging
logging.basicConfig(filename=LOG_FILE, level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

# Load configuration
config = configparser.ConfigParser()
config.read(CONFIG_FILE)

# Load simulation variables
simvars = configparser.ConfigParser()
simvars.read(SIMVAR_FILE)

# Setup UDP socket
server_ip = config['DEFAULT']['ServerIP']
server_port = config['DEFAULT']['ServerPort']
socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Initialize console and commands
console = Console()
commands = Commands(simvars, socket)

# Main loop
try:
    while True:
        command = console.get_command()
        if command is None:
            break
        response = commands.execute(command)
        console.display_response(response)
except KeyboardInterrupt:
    print('Exiting program...')
finally:
    socket.close()
    logging.info('Program exited')
