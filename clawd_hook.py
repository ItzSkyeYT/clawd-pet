"""
Claude Code hook: tells the running Clawd pet what Claude Code is doing.

Installed by tools/install_hooks.py as an async hook on the session, prompt,
tool, permission and stop events. It forwards only the event name, the tool
name, the session id and the name of the session's folder (for his status
bubble; never the full path, and never tool inputs, which can hold file
contents or commands) over a local socket (a named pipe on Windows), and
always exits 0 without printing anything, so it can never block, slow or
change what Claude Code does.

Stdlib only; run with `python3 -S` for a fast start.
"""

import json
import os
import socket
import sys
import tempfile


def socket_path():
    """Where the pet listens. Keep in sync with claude_pet.socket_path()."""
    if os.environ.get("CLAWD_PET_SOCKET"):
        return os.environ["CLAWD_PET_SOCKET"]
    if sys.platform == "win32":
        return r"\\.\pipe\clawd-pet"            # a named pipe: no Unix sockets in Python there
    base = os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()
    return os.path.join(base, "clawd-pet.sock")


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
        payload = json.loads(sys.stdin.read() or "{}")
        if not isinstance(payload, dict):
            return
        line = (json.dumps(message(payload)) + "\n").encode()
        path = socket_path()
        if path.startswith("\\\\.\\pipe\\"):
            with open(path, "wb", buffering=0) as pipe:
                pipe.write(line)
            return
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(0.3)
        s.connect(path)
        s.sendall(line)
        s.close()
    except Exception:
        pass                        # no pet running, or anything else: stay silent


if __name__ == "__main__":
    main()
    sys.exit(0)
