"""Run the system tools while streaming their output line by line.

The libimobiledevice tools print progress with ``printf`` and flush per line
only when stdout is a terminal. On POSIX the child is therefore attached to a
pseudo terminal, so the interface receives the output (and the percentages) as
soon as the tool writes it.
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import threading
from typing import Callable, Optional, Sequence

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")
# (pattern, is_fraction)
PROGRESS_PATTERNS = (
    (re.compile(r"\[\s*(\d{1,3})\s*%"), False),
    (re.compile(r"(\d{1,3})\s*%"), False),
    (re.compile(r"progress[^0-9]{0,12}(\d{1,3})\b", re.IGNORECASE), False),
    (re.compile(r"\[\s*(\d{1,3})\s*/\s*(\d{1,3})\s*\]"), True),
    (re.compile(r"step\s*(\d{1,3})\s*/\s*(\d{1,3})", re.IGNORECASE), True),
)

LineCallback = Callable[[str], None]
ProgressCallback = Callable[[int], None]


def parse_progress(line: str) -> Optional[int]:
    """Return the 0-100 percentage contained in ``line``, if any."""
    for pattern, is_fraction in PROGRESS_PATTERNS:
        match = pattern.search(line)
        if not match:
            continue
        if is_fraction:
            done, total = int(match.group(1)), int(match.group(2))
            if total > 0:
                return max(0, min(100, round(done * 100 / total)))
            continue
        value = int(match.group(1))
        if 0 <= value <= 100:
            return value
    return None


def _split_index(text: str) -> Optional[int]:
    """Index of the first ``\\n`` or ``\\r`` in ``text``."""
    positions = [index for index in (text.find("\n"), text.find("\r")) if index >= 0]
    return min(positions) if positions else None


def format_command(argv: Sequence[str]) -> str:
    """A copy-pasteable representation of ``argv`` for the log."""
    if os.name == "nt":
        return subprocess.list2cmdline(list(argv))
    parts = []
    for part in argv:
        if part and all(character.isalnum() or character in "@%_+=:,./-" for character in part):
            parts.append(part)
        else:
            parts.append("'" + part.replace("'", "'\\''") + "'")
    return " ".join(parts)


class CommandRunner:
    """A single external command whose output is streamed to the interface."""

    def __init__(self, argv: Sequence[str]):
        self.argv = list(argv)
        self._process: Optional[subprocess.Popen] = None
        self._cancel = threading.Event()

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()

    def cancel(self) -> None:
        """Ask the command to stop; the process group is terminated."""
        self._cancel.set()
        process = self._process
        if process is None or process.poll() is not None:
            return
        try:
            if os.name == "posix":
                os.killpg(os.getpgid(process.pid), signal.SIGTERM)
            else:
                process.terminate()
        except OSError:
            pass

    def _spawn(self):
        env = os.environ.copy()
        env.setdefault("PYTHONIOENCODING", "utf-8")
        kwargs = dict(stdin=subprocess.DEVNULL, env=env, cwd=None)
        if os.name == "posix":
            import pty

            master, slave = pty.openpty()
            process = subprocess.Popen(
                self.argv,
                stdout=slave,
                stderr=slave,
                start_new_session=True,
                close_fds=True,
                **kwargs,
            )
            os.close(slave)
            return process, master
        process = subprocess.Popen(
            self.argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            **kwargs,
        )
        return process, None

    @staticmethod
    def _dispatch(
        segment: str, on_line: LineCallback, on_progress: Optional[ProgressCallback]
    ) -> None:
        clean = ANSI_RE.sub("", segment).rstrip()
        if not clean.strip():
            return
        on_line(clean)
        if on_progress is not None:
            value = parse_progress(clean)
            if value is not None:
                on_progress(value)

    def run(
        self,
        on_line: LineCallback,
        on_progress: Optional[ProgressCallback] = None,
    ) -> int:
        """Blocking execution. Returns the exit code (127 when the tool is missing)."""
        try:
            process, master = self._spawn()
        except FileNotFoundError:
            on_line(f"Comando non trovato: {self.argv[0]}")
            return 127
        except OSError as exc:
            on_line(f"Impossibile avviare il comando: {exc}")
            return 126

        self._process = process
        buffer = ""

        def feed(text: str) -> None:
            nonlocal buffer
            buffer += text
            while True:
                cut = _split_index(buffer)
                if cut is None:
                    break
                segment, buffer = buffer[:cut], buffer[cut + 1 :]
                self._dispatch(segment, on_line, on_progress)

        try:
            if master is None:
                assert process.stdout is not None
                while True:
                    chunk = process.stdout.readline()
                    if not chunk:
                        break
                    feed(chunk)
            else:
                while True:
                    try:
                        data = os.read(master, 4096)
                    except OSError:
                        break
                    if not data:
                        break
                    feed(data.decode("utf-8", "replace"))
        finally:
            if buffer.strip():
                self._dispatch(buffer, on_line, on_progress)
            if master is not None:
                try:
                    os.close(master)
                except OSError:
                    pass

        return process.wait()
