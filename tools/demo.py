"""
A short show for filming the running Clawd (about 75 seconds).

    .venv\\Scripts\\python tools\\demo.py [--delay 20]

He's told to stop wandering and to ignore Claude Code while it runs, so nothing
interrupts; both settings are put back afterwards. Two temporary windows give
him something to climb.
"""

import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtCore import Qt  # noqa: E402
from PyQt6.QtWidgets import QApplication, QLabel  # noqa: E402

import clawd_hook  # noqa: E402

app = QApplication([])


def send(msg, reply=False):
    s = clawd_hook.connect(clawd_hook.socket_path(), 5)
    s.sendall((json.dumps(msg) + "\n").encode())
    got = b""
    while reply and not got.endswith(b"\n"):
        chunk = s.recv(65536)
        if not chunk:
            break
        got += chunk
    s.close()
    return json.loads(got) if reply else None


def status():
    return send({"cmd": "status"}, reply=True)


def pause(seconds):
    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        time.sleep(0.01)


def play(name, limit=30, after=0.8):
    """One scene, start to finish."""
    print(name, flush=True)
    send({"cmd": "play", "action": name})
    pause(0.8)
    end = time.time() + limit
    while time.time() < end and status()["action"] != "idle":
        pause(0.2)
    pause(after)


def window(title, x, y, w, h):
    win = QLabel(title)
    win.setWindowTitle(title)
    win.setAlignment(Qt.AlignmentFlag.AlignCenter)
    win.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowStaysOnTopHint)
    win.setStyleSheet(
        "color: white; font: 600 22px 'Segoe UI';"
        "background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7b3fe4, stop:1 #ec5fb0);"
    )
    win.setGeometry(x, y, w, h)
    win.show()
    return win


def countdown(seconds, hide_at=2):
    """Wait `seconds`, showing a small count that's gone when `hide_at` are left.
    A tool window, so he doesn't take it for something to stand on."""
    card = QLabel()
    card.setAlignment(Qt.AlignmentFlag.AlignCenter)
    card.setWindowFlags(
        Qt.WindowType.Tool
        | Qt.WindowType.FramelessWindowHint
        | Qt.WindowType.WindowStaysOnTopHint
        | Qt.WindowType.WindowDoesNotAcceptFocus
        | Qt.WindowType.WindowTransparentForInput
    )
    card.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    card.setStyleSheet(
        "color: white; font: 700 54px 'Segoe UI';"
        "background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7b3fe4, stop:1 #ec5fb0);"
    )
    area = app.primaryScreen().availableGeometry()
    card.setGeometry(area.center().x() - 60, area.top() + 80, 120, 100)
    end = time.time() + seconds
    while (left := end - time.time()) > hide_at:
        card.setText(str(math.ceil(left)))
        card.show()
        pause(0.05)
    card.close()
    pause(max(0.0, end - time.time()))


def main():
    delay = (
        float(sys.argv[sys.argv.index("--delay") + 1]) if "--delay" in sys.argv else 20
    )
    before = status()
    send({"cmd": "set", "pref": "claude", "value": False})
    send({"cmd": "set", "pref": "quiet", "value": True})
    windows = []
    try:
        countdown(delay)
        area = app.primaryScreen().availableGeometry()
        left, floor = area.left(), area.top() + area.height()
        play("entrance")
        play("wave")
        play("dance")

        first = window(
            "hi clawd!", left + area.width() // 2 - 360, floor - 330, 460, 230
        )
        windows.append(first)
        pause(1.5)
        play("walk_up_window", after=1.5)
        home = first.pos()
        print("ride", flush=True)
        for step in range(241):  # slide it about with him on top
            first.move(
                home.x() + round(170 * math.sin(step / 240 * 2 * math.pi)),
                home.y() - round(70 * math.sin(step / 240 * math.pi)),
            )
            pause(0.016)
        pause(1)

        second = window("jump!", first.x() + 600, floor - 390, 320, 210)
        windows.append(second)
        pause(1.5)
        play("window_jump")
        print("close", flush=True)
        second.close()  # the floor goes from under him
        pause(1.5)
        end = time.time() + 15
        while time.time() < end and status()["action"] != "idle":
            pause(0.2)
        first.close()
        pause(1)

        for scene in ("work", "attention", "celebrate", "cloud", "sparkler", "wave"):
            play(scene)
    finally:
        for win in windows:
            win.close()
        for key in ("claude", "quiet"):
            send({"cmd": "set", "pref": key, "value": before[key]})
    print("done", flush=True)


if __name__ == "__main__":
    main()
