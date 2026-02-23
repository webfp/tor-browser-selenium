"""
TBBinary — lightweight wrapper around the Tor Browser (Firefox) process.

In Selenium < 4.40 this module subclassed ``FirefoxBinary``.  That class was
deprecated in Selenium 4.x and fully removed in 4.40.0 (see
https://github.com/SeleniumHQ/selenium/blob/trunk/py/CHANGES).

The modern Selenium API no longer requires a ``FirefoxBinary`` object:
``Options.binary`` accepts a plain filesystem path (str / ``pathlib.Path``),
and the ``Service`` object owns the geckodriver life-cycle.  ``TBBinary`` is
therefore re-implemented as a standalone helper that only manages the *browser*
process itself — primarily to provide the ``kill()`` method that some callers
rely on when the browser becomes unresponsive.
"""

from __future__ import annotations

import subprocess
from typing import IO, Optional


class TBBinary:
    """Manage the Tor Browser (Firefox) process independently of Selenium.

    This class replaces the former ``FirefoxBinary``-based implementation and
    is compatible with Selenium >= 4.40.0.

    Parameters
    ----------
    firefox_path:
        Absolute path to the ``firefox`` binary inside the Tor Browser bundle.
    log_file:
        Optional writable file-like object that receives the browser's stdout
        and stderr output.  Pass ``None`` (the default) to discard output.
    """

    def __init__(
        self,
        firefox_path: str,
        log_file: Optional[IO[str]] = None,
    ) -> None:
        self.firefox_path = firefox_path
        self.log_file = log_file
        self.process: Optional[subprocess.Popen] = None  # type: ignore[type-arg]

    # ------------------------------------------------------------------
    # Process control
    # ------------------------------------------------------------------

    def launch_browser(self, profile: str, timeout: int = 30) -> None:
        """Start the Tor Browser process with a given Firefox profile.

        Parameters
        ----------
        profile:
            Path to the Firefox profile directory that should be used.
        timeout:
            Unused; kept for API compatibility with callers that previously
            passed a timeout to the legacy ``FirefoxBinary.launch_browser()``.
        """
        sink = self.log_file or subprocess.DEVNULL
        self.process = subprocess.Popen(
            [self.firefox_path, "--profile", profile],
            stdout=sink,
            stderr=sink,
        )

    def kill(self) -> None:
        """Forcefully terminate the browser process.

        Safe to call even if the process has already exited or was never
        started — in those cases the method is a no-op.
        """
        if self.process is not None and self.process.poll() is None:
            self.process.kill()
            self.process.wait()

    # ------------------------------------------------------------------
    # Context-manager support
    # ------------------------------------------------------------------

    def __enter__(self) -> "TBBinary":
        return self

    def __exit__(self, *args: object) -> None:
        self.kill()
