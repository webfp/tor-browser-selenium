import subprocess


class TBBinary:
    '''
    Manage the Tor Browser (Firefox) binary process.

    FirefoxBinary was removed in Selenium 4. This class replaces the previous
    TBBinary(FirefoxBinary) subclass and provides only the process-management
    functionality that tbselenium relies on internally.
    '''

    def __init__(self, firefox_path=None, log_file=None):
        self.firefox_path = firefox_path
        self.log_file = log_file
        self.process = None

    def kill(self):
        """Kill the browser process if it is still running."""
        if self.process and self.process.poll() is None:
            self.process.kill()
            self.process.wait()
