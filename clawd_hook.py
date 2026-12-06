"""
Claude Code hook: tells the running Clawd pet what Claude Code is doing.

Installed by tools/install_hooks.py as an async hook on the session, prompt,
tool, permission and stop events. It forwards only the event name, the tool
name, the session id and the name of the session's folder (for his status
bubble; never the full path, and never tool inputs, which can hold file
contents or commands) over a Unix socket (a named pipe on Windows), and
always exits 0 without printing anything, so it can never block, slow or
change what Claude Code does.

Stdlib only; run with `python3 -S` for a fast start.
"""

import json
import os
import socket
import sys
import tempfile
import time

PIPES = "\\\\.\\pipe\\"


def socket_path():
    """Where the pet listens. Keep in sync with claude_pet.socket_path()."""
    if os.environ.get("CLAWD_PET_SOCKET"):
        return os.environ["CLAWD_PET_SOCKET"]
    if sys.platform == "win32":                 # one pipe per user
        user = os.environ.get("USERNAME") or "user"
        return PIPES + "clawd-pet-" + "".join(c if c.isalnum() else "_" for c in user)
    base = os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()
    return os.path.join(base, "clawd-pet.sock")


def pipe_name(path):
    """A Windows pipe's name for `path`: pipe names can't hold backslashes."""
    if path.startswith(PIPES):
        return path
    return PIPES + path.replace("\\", "/").replace(":", "")


class Pipe:
    """The client end of a named pipe, with the socket methods used here.

    Writing to a Windows pipe waits for the other end to read, so everything is
    overlapped and gives up after `timeout`: a stuck pet never holds up Claude Code."""

    def __init__(self, path, timeout):
        import _winapi
        self.api, self.timeout = _winapi, timeout
        end = time.monotonic() + timeout
        while True:
            try:
                self.handle = _winapi.CreateFile(
                    pipe_name(path), _winapi.GENERIC_READ | _winapi.GENERIC_WRITE, 0, _winapi.NULL,
                    _winapi.OPEN_EXISTING, _winapi.FILE_FLAG_OVERLAPPED, _winapi.NULL)
                return
            except FileNotFoundError:
                raise                           # nobody's listening
            except OSError:                     # busy with another client: try again
                if time.monotonic() >= end:
                    raise
                time.sleep(0.01)

    def _finish(self, overlapped, error):
        """Wait for a started read or write; how many bytes it moved."""
        if error == self.api.ERROR_IO_PENDING:
            waited = self.api.WaitForSingleObject(overlapped.event, int(self.timeout * 1000))
            if waited != self.api.WAIT_OBJECT_0:
                overlapped.cancel()
                try:
                    overlapped.GetOverlappedResult(True)
                except OSError:
                    pass
                raise TimeoutError("the pet didn't answer")
        return overlapped.GetOverlappedResult(True)[0]

    def sendall(self, data):
        while data:
            overlapped, error = self.api.WriteFile(self.handle, data, overlapped=True)
            data = data[self._finish(overlapped, error):]

    def recv(self, size):
        """Up to `size` bytes; b"" once the other end has gone."""
        try:
            overlapped, error = self.api.ReadFile(self.handle, size, overlapped=True)
            self._finish(overlapped, error)
        except BrokenPipeError:
            return b""
        return bytes(overlapped.getbuffer() or b"")

    def close(self):
        if self.handle is not None:
            self.api.CloseHandle(self.handle)
            self.handle = None


def connect(path, timeout):
    """A connection to the pet listening at `path`; OSError if there's none."""
    if sys.platform == "win32":
        return Pipe(path, timeout)
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(timeout)
    s.connect(path)
    return s


def message(payload):
    msg = {
        "event": str(payload.get("hook_event_name", ""))[:40],
        "session": str(payload.get("session_id", ""))[:80],
    }
    if payload.get("tool_name"):
        msg["tool"] = str(payload["tool_name"])[:60]
    if payload.get("notification_type"):
        msg["kind"] = str(payload["notification_type"])[:40]
    if payload.get("cwd"):                      # just the folder's name, for the status bubble
        name = os.path.basename(str(payload["cwd"]).replace("\\", "/").rstrip("/"))
        if name:
            msg["project"] = name[:40]
    return msg


def main():
    try:
        # as bytes: Windows would otherwise decode a prompt with its own code page
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
        if not isinstance(payload, dict):
            return
        s = connect(socket_path(), 1.0 if sys.platform == "win32" else 0.3)
        s.sendall((json.dumps(message(payload)) + "\n").encode())
        s.close()
    except Exception:
        pass                        # no pet running, or anything else: stay silent


if __name__ == "__main__":
    main()
    sys.exit(0)
