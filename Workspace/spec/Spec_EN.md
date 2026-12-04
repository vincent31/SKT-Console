FSK-Console | Commander Sender

Development Specification  •  English translation

Client application | Python 3.11+ | Windows 11
# 1. Objective
Project name: FSK-Console (Flight Sim Kit) 

Subproject name: Commander sender 

Subproject description:

UDP client

Sends GET, SET, and INFO commands to a proxy server connected to Flight Simulator

Command-line user interface

Develop a Python application that can:

Send GET, SET, and INFO commands to a proxy server connected to Flight Simulator from an integrated console.

Receive responses and display them in the console.

The user must be able to:

Type a `get`, `set`, `status`, or `info` command at the `>` prompt.

Enter parameters after the command.

Read the command response.

Navigate command history using the Up and Down arrow keys.

Return to the `>` prompt after a command has been executed.
# 2. Target Users
A developer building software for a home cockpit.

An enthusiast installing a home cockpit.
# 3. Technical Environment
Language: Python 3.11 or later

Graphical user interface: Tkinter

Storage: Local JSON files

Target operating system: Windows 11

Encoding: UTF-8
# 4. Scope
This specification covers the client.

A separate specification will be written for the server component.
# 5. Command Definitions
`GET` or `get`:

Format: `get`

`SET` or `set`:

Format: `set`

The value is an integer or a floating-point number.

`STATUS`, `status`, or `sta`:

Format: `sta`

`INFO` or `info`:

Format: `info`

`CONNECT`, `CON`, `connect`, or `con`:

Format: `con`

Establishes a UDP connection to the server.
# 6. Variables
Variable names are stored in `src\utils\simvar.ini`.

Each line defines a variable (simvar) and its binary identifier (simvar index or SID).

`[ALTITUDE] = [1]`

`[SPEED]    = [2]`

`[VARIO]    = [3]`

`[GEAR]     = [4]`
# 7. Communication Frame
When the user presses `ENTER`:

The input line is parsed.

The command is identified.

Parameters are read according to the command format.

A frame is constructed using the specified format.

The frame is sent to the server.
# 8. Development Constraints
Use standard Python APIs.

Store the server IP address in `src\utils\config.ini`.

Use the UDP protocol to communicate with the server.

Provide a test mode to test the application without a server.

Check whether the server is available when the application starts.

If the server is unavailable, automatically switch to test mode; the current mode must be visibly indicated.

In simulation mode, display detailed parsing information.

A parameter in `config.ini` must enable logging.

Generate a log file containing details of the various processing operations: `skt_client.log`.

Launch command: `cmd_sender.bat`.
# 9. Code Organization
`src/`

`├── main.py`

`├── commands.py`

`├── console.py`

`├── main_window.py`

`├── config.ini`

`├── simvars.ini`

`└── client.log`
