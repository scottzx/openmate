"""Daemon process management."""

import os
import signal
import sys
from pathlib import Path


class PIDFile:
    """Manage PID file for daemon process."""

    def __init__(self, pidfile: Path | str = "/tmp/openmate.pid"):
        """
        Initialize PID file manager.

        Args:
            pidfile: Path to PID file
        """
        self.pidfile = Path(pidfile)

    def read(self) -> int | None:
        """
        Read PID from file.

        Returns:
            PID or None if file doesn't exist
        """
        if not self.pidfile.exists():
            return None

        with open(self.pidfile) as f:
            return int(f.read().strip())

    def write(self, pid: int) -> None:
        """
        Write PID to file.

        Args:
            pid: Process ID
        """
        self.pidfile.parent.mkdir(parents=True, exist_ok=True)

        with open(self.pidfile, "w") as f:
            f.write(str(pid))

    def remove(self) -> None:
        """Remove PID file."""
        if self.pidfile.exists():
            self.pidfile.unlink()

    def is_running(self) -> bool:
        """
        Check if process is running.

        Returns:
            True if process is running
        """
        pid = self.read()
        if pid is None:
            return False

        # Check if process exists
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False


class Daemon:
    """Daemon process manager."""

    def __init__(self, pidfile: Path | str = "/tmp/openmate.pid"):
        """
        Initialize daemon.

        Args:
            pidfile: Path to PID file
        """
        self.pidfile = PIDFile(pidfile)
        self._shutdown_handlers = []

    def start(self) -> None:
        """Start daemon process."""
        if self.pidfile.is_running():
            print(f"Daemon already running with PID {self.pidfile.read()}")
            sys.exit(1)

        # Fork first time
        self._fork()

        # Decouple from parent environment
        os.chdir("/")
        os.setsid()
        os.umask(0)

        # Fork second time
        self._fork()

        # Redirect standard file descriptors
        sys.stdout.flush()
        sys.stderr.flush()

        # Write PID file
        self.pidfile.write(os.getpid())

        # Setup signal handlers
        signal.signal(signal.SIGTERM, self._signal_handler)
        signal.signal(signal.SIGINT, self._signal_handler)

        print(f"Daemon started with PID {os.getpid()}")

    def stop(self) -> None:
        """Stop daemon process."""
        pid = self.pidfile.read()

        if pid is None:
            print("Daemon is not running")
            sys.exit(1)

        if not self.pidfile.is_running():
            print(f"Daemon PID file exists but process {pid} is not running")
            self.pidfile.remove()
            sys.exit(1)

        # Send SIGTERM
        try:
            os.kill(pid, signal.SIGTERM)
            print(f"Sent SIGTERM to daemon (PID {pid})")
        except OSError as e:
            print(f"Failed to stop daemon: {e}")
            sys.exit(1)

        # Wait for process to stop
        import time

        for _ in range(10):
            time.sleep(0.1)
            if not self.pidfile.is_running():
                self.pidfile.remove()
                print("Daemon stopped")
                return

        print("Daemon did not stop gracefully, forcing...")
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass

        self.pidfile.remove()
        print("Daemon killed")

    def restart(self) -> None:
        """Restart daemon process."""
        self.stop()
        self.start()

    def status(self) -> None:
        """Show daemon status."""
        pid = self.pidfile.read()

        if pid is None:
            print("Daemon: stopped")
            sys.exit(1)

        if self.pidfile.is_running():
            print(f"Daemon: running (PID {pid})")
            sys.exit(0)
        else:
            print(f"Daemon: stale PID file (PID {pid})")
            self.pidfile.remove()
            sys.exit(1)

    def _fork(self) -> None:
        """Fork process."""
        try:
            pid = os.fork()
            if pid > 0:
                # Parent exits
                sys.exit(0)
        except OSError as e:
            print(f"Fork failed: {e}", file=sys.stderr)
            sys.exit(1)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        print(f"Received signal {signum}, shutting down...")

        # Call shutdown handlers
        for handler in self._shutdown_handlers:
            try:
                handler()
            except Exception as e:
                print(f"Shutdown handler error: {e}")

        # Remove PID file
        self.pidfile.remove()

        sys.exit(0)

    def register_shutdown_handler(self, handler):
        """
        Register a shutdown handler.

        Args:
            handler: Callable to run on shutdown
        """
        self._shutdown_handlers.append(handler)


def daemonize(pidfile: Path | str = "/tmp/openmate.pid") -> None:
    """
    Daemonize current process.

    Args:
        pidfile: Path to PID file
    """
    daemon = Daemon(pidfile)
    daemon.start()
