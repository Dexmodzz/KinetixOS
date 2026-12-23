"""Read-only software status for the KinetixOS installer.

The installation source and software selection screens are hidden, but they
also kept "Begin Installation" disabled until the repositories were reachable
and the package set resolved. This entry keeps that gate, so an unreachable
repository is reported before any disk is changed. It cannot be opened.
"""

from pyanaconda.core.constants import THREAD_PAYLOAD, THREAD_SOFTWARE_WATCHER
from pyanaconda.core.i18n import _
from pyanaconda.core.threads import thread_manager
from pyanaconda.core.timer import Timer
from pyanaconda.payload.manager import payloadMgr
from pyanaconda.ui.communication import hubQ
from pyanaconda.ui.gui.spokes.software_selection import SoftwareSelectionSpoke

__all__ = ["KinetixSoftwareStatusSpoke"]

RETRY_SECONDS = 20


class KinetixSoftwareStatusSpoke(SoftwareSelectionSpoke):
    """Show whether the preconfigured software is ready to install."""

    title = "KinetixOS"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._retry_timer = Timer()

    @staticmethod
    def get_screen_id():
        """Return a unique id of this UI screen."""
        return "kinetixos-software-status"

    @property
    def sensitive(self):
        """The software cannot be changed, so the entry never opens."""
        return False

    @property
    def status(self):
        """Describe the state without offering any choice."""
        if self._processing_data:
            return _("Processing...")
        if not self._source_is_set:
            return "Repositories unreachable; check the network"
        if self._errors:
            return _("Error checking software selection")
        return "Preconfigured"

    def initialize(self):
        """Follow the repository setup, which the hidden screens used to do."""
        payloadMgr.started_signal.connect(self._on_payload_started)
        payloadMgr.stopped_signal.connect(self._on_payload_stopped)
        payloadMgr.failed_signal.connect(self._on_payload_failed)
        super().initialize()

        # The setup may have failed before the signals were connected.
        if not payloadMgr.is_running and not payloadMgr.report.is_valid():
            self._on_payload_failed()

    def _on_payload_started(self):
        self._retry_timer.cancel()
        hubQ.send_not_ready(self.__class__.__name__)

    def _on_payload_stopped(self):
        # The initial watcher already waits for the setup and checks it.
        if not thread_manager.get(THREAD_SOFTWARE_WATCHER):
            thread_manager.add_thread(
                name=THREAD_SOFTWARE_WATCHER,
                target=self._recheck
            )

    def _recheck(self):
        """Validate the package set again after the repositories changed."""
        thread_manager.wait(THREAD_PAYLOAD)
        self._initialize_selection()
        hubQ.send_ready(self.__class__.__name__)

    def _on_payload_failed(self):
        # Nobody can fix the source by hand, so keep trying.
        self._retry_timer.cancel()
        self._retry_timer.timeout_sec(RETRY_SECONDS, self._retry)

    def _retry(self):
        if not payloadMgr.is_running and not self.payload.is_ready():
            payloadMgr.start(self.payload)
        return False
