import configparser
import logging
from pathlib import Path
from main_window import MainWindow
from simvars import load_simvars
from test_mode import TestServer
from udp_client import UdpClient

ROOT = Path(__file__).resolve().parent

def configure_logging(enabled: bool):
    logging.basicConfig(
        filename=ROOT / "skt_client.log" if enabled else None,
        level=logging.INFO if enabled else logging.CRITICAL,
        encoding="utf-8",
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )

def main():
    cfg = configparser.ConfigParser()
    cfg.read(ROOT / "config.ini", encoding="utf-8")
    configure_logging(cfg.getboolean("application", "logging", fallback=True))
    host = cfg.get("server", "host", fallback="127.0.0.1")
    port = cfg.getint("server", "port", fallback=5005)
    timeout = cfg.getfloat("server", "timeout", fallback=1.0)
    force_test = cfg.getboolean("application", "force_test_mode", fallback=False)
    simvar_path = ROOT / "utils" / "simvar.ini"
    if not simvar_path.exists():
        simvar_path = ROOT / "simvars.ini"
    simvars = load_simvars(simvar_path)
    udp = UdpClient(host, port, timeout)
    test_mode = force_test or not udp.probe()
    transport = TestServer() if test_mode else udp
    MainWindow(transport, simvars, test_mode).mainloop()

if __name__ == "__main__":
    main()
