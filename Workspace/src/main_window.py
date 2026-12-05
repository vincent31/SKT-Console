import logging
import tkinter as tk
from tkinter import ttk
from commands import parse_command, CommandError
from protocol import build_frame

LOG = logging.getLogger(__name__)

class MainWindow(tk.Tk):
    def __init__(self, transport, simvars, test_mode: bool):
        super().__init__()
        self.transport = transport
        self.simvars = simvars
        self.test_mode = test_mode
        self.history: list[str] = []
        self.history_index = 0
        self.title("FSK-Console | Commander Sender")
        self.geometry("820x520")
        self._build()

    def _build(self):
        mode = "TEST MODE" if self.test_mode else "UDP SERVER"
        self.mode_label = ttk.Label(self, text=f"Mode: {mode}")
        self.mode_label.pack(anchor="w", padx=10, pady=(10, 4))
        self.output = tk.Text(self, state="disabled", wrap="word", font=("Consolas", 10))
        self.output.pack(fill="both", expand=True, padx=10, pady=4)
        row = ttk.Frame(self)
        row.pack(fill="x", padx=10, pady=(4, 10))
        ttk.Label(row, text=">").pack(side="left")
        self.entry = ttk.Entry(row)
        self.entry.pack(side="left", fill="x", expand=True, padx=(6, 0))
        self.entry.bind("<Return>", self.execute)
        self.entry.bind("<Up>", self.previous)
        self.entry.bind("<Down>", self.next)
        self.entry.focus_set()
        self.write("Commands: get <var>, set <var> <value>, sta, info, con")

    def write(self, message: str):
        self.output.configure(state="normal")
        self.output.insert("end", message + "\n")
        self.output.see("end")
        self.output.configure(state="disabled")

    def execute(self, _event=None):
        line = self.entry.get().strip()
        if not line:
            return "break"
        self.entry.delete(0, "end")
        self.history.append(line)
        self.history_index = len(self.history)
        self.write(f"> {line}")
        try:
            command = parse_command(line)
            frame = build_frame(command, self.simvars)
            if self.test_mode:
                self.write(f"[parse] command={command.name} args={list(command.args)}")
                self.write(f"[frame] {frame!r}")
            LOG.info("command=%s args=%s frame=%r", command.name, command.args, frame)
            response = self.transport.exchange(frame)
            LOG.info("response=%s", response)
            self.write(response)
        except (CommandError, OSError, ValueError) as exc:
            LOG.exception("Processing error")
            self.write(f"ERROR: {exc}")
        return "break"

    def previous(self, _event=None):
        if self.history:
            self.history_index = max(0, self.history_index - 1)
            self._show_history()
        return "break"

    def next(self, _event=None):
        if self.history:
            self.history_index = min(len(self.history), self.history_index + 1)
            if self.history_index == len(self.history):
                self.entry.delete(0, "end")
            else:
                self._show_history()
        return "break"

    def _show_history(self):
        self.entry.delete(0, "end")
        self.entry.insert(0, self.history[self.history_index])
