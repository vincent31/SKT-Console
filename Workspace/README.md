# FSK-Console - Commander Sender

Python 3.11+ / Windows 11 / standard library only.

## Run
1. Edit `src/config.ini`.
2. Edit `src/utils/simvar.ini` if needed.
3. Double-click `cmd_sender.bat`, or run `python src\main.py`.

## Commands
- `get ALTITUDE`
- `set SPEED 125.5`
- `sta`
- `info`
- `con`

## Protocol assumption
The supplied specification describes command parsing and UDP, but does not define an exact binary frame layout. This implementation therefore sends UTF-8 textual frames (`GET <SID>`, `SET <SID> <value>`, `STA`, `INFO`, `CON`). The framing is isolated in `src/protocol.py` so it can be replaced when the server wire format is defined.
