#!/usr/bin/python3
"""Exercise the installer software gate against stubbed Anaconda modules."""

import importlib.util
from pathlib import Path
import sys
import types
from unittest import mock

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parent.parent
ADDON = REPO / ("branding/anaconda/usr/share/anaconda/addons/"
                "org_kinetixos_installer/gui/spokes/software_status.py")


class Signal:
    def __init__(self):
        self.callbacks = []

    def connect(self, callback):
        self.callbacks.append(callback)

    def emit(self):
        for callback in self.callbacks:
            callback()


class ParentSpoke:
    """The parts of SoftwareSelectionSpoke that the add-on relies on."""

    def __init__(self, payload):
        self.payload = payload
        self._errors = []
        self._processing_data = False
        self.initialized = 0
        self.checked = 0

    @property
    def _source_is_set(self):
        return self.payload.is_ready()

    def initialize(self):
        self.initialized += 1

    def _initialize_selection(self):
        self.checked += 1


manager = types.SimpleNamespace(
    started_signal=Signal(), stopped_signal=Signal(), failed_signal=Signal(),
    is_running=False, report=mock.Mock(), start=mock.Mock())
manager.report.is_valid.return_value = True
hub, threads, timer = mock.Mock(), mock.Mock(), mock.Mock()
threads.get.return_value = None

for name, members in {
        "core.constants": {"THREAD_PAYLOAD": "payload", "THREAD_SOFTWARE_WATCHER": "watcher"},
        "core.i18n": {"_": lambda text: text},
        "core.threads": {"thread_manager": threads},
        "core.timer": {"Timer": lambda: timer},
        "payload.manager": {"payloadMgr": manager},
        "ui.communication": {"hubQ": hub},
        "ui.gui.spokes.software_selection": {"SoftwareSelectionSpoke": ParentSpoke}}.items():
    parts = ("pyanaconda." + name).split(".")
    for end in range(1, len(parts) + 1):
        sys.modules.setdefault(".".join(parts[:end]), types.ModuleType(".".join(parts[:end])))
    vars(sys.modules[".".join(parts)]).update(members)

spec = importlib.util.spec_from_file_location("software_status", ADDON)
addon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(addon)

payload = mock.Mock()
payload.is_ready.return_value = False
spoke = addon.KinetixSoftwareStatusSpoke(payload)
name = "KinetixSoftwareStatusSpoke"

# The hidden parent must not hide this subclass, and nobody can open it.
assert type(spoke).__name__ == name
assert spoke.sensitive is False
assert "mandatory" not in vars(type(spoke)) and "completed" not in vars(type(spoke))

spoke.initialize()
assert spoke.initialized == 1
timer.timeout_sec.assert_not_called()
manager.started_signal.emit()
hub.send_not_ready.assert_called_once_with(name)

# A failed repository setup is retried without any user choice.
manager.failed_signal.emit()
timer.timeout_sec.assert_called_once_with(addon.RETRY_SECONDS, spoke._retry)
assert "unreachable" in spoke.status
assert spoke._retry() is False
manager.start.assert_called_once_with(payload)
manager.is_running = True
assert spoke._retry() is False
manager.start.assert_called_once()
manager.is_running = False

# Every finished setup revalidates the packages before the hub is released.
manager.stopped_signal.emit()
target = threads.add_thread.call_args.kwargs["target"]
payload.is_ready.return_value = True
target()
threads.wait.assert_called_with("payload")
assert spoke.checked == 1
hub.send_ready.assert_called_once_with(name)
assert spoke.status == "Preconfigured"
spoke._retry()
manager.start.assert_called_once()

# The initial watcher is not duplicated; package errors stay visible.
threads.get.return_value = object()
manager.stopped_signal.emit()
threads.add_thread.assert_called_once()
spoke._errors = ["missing package"]
assert spoke.status == "Error checking software selection"

# A failure that precedes initialization is retried too.
timer.timeout_sec.reset_mock()
manager.report.is_valid.return_value = False
addon.KinetixSoftwareStatusSpoke(payload).initialize()
timer.timeout_sec.assert_called_once()

print("Installer software status: PASS")
