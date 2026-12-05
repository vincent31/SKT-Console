#!/usr/bin/env python3
import sys
from config import get_config
from commands import parse_command, execute_command
from console import run_console
from config import get_config
from simvars import load_simvars

def main():
    config = get_config()
    simvars = load_simvars()

    if config.get('test_mode', False):
        print("Running in test mode.")
    run_console(parse_command, execute_command, simvars)

if __name__ == "__main__":
    sys.exit(main())
