"""
What Linux tells about the battery and about what's playing, for his playtime:
the kernel's power supplies, and media players over MPRIS (the D-Bus interface
they all speak: Spotify, browsers, VLC, mpv with its plugin...). Nothing is
captured or listened to: a player says whether it's playing and what, and that
stays in memory, never saved or sent anywhere.
"""

import os
import shutil
import subprocess

SUPPLIES = "/sys/class/power_supply"
MPRIS = "org.mpris.MediaPlayer2."
MPRIS_PATH = "/org/mpris/MediaPlayer2"
PLAYER = "org.mpris.MediaPlayer2.Player"
PLUGGED = ("Charging", "Full", "Not charging")   # a battery's status when the charger's in


def _read(folder, name):
    try:
        with open(os.path.join(folder, name)) as f:
            return f.read().strip()
    except OSError:
        return ""


def power_status(root=SUPPLIES):
    """(plugged in, battery percent or None), like win_desktop.power_status().
    Only the computer's own batteries count: a mouse's or a pen's says "Device"."""
    try:
        names = sorted(os.listdir(root))
    except OSError:
        return True, None
    mains, percent, status = None, None, ""
    for name in names:
        folder = os.path.join(root, name)
        kind = _read(folder, "type")
        if kind == "Mains":
            mains = bool(mains) or _read(folder, "online") == "1"
        elif kind == "Battery" and _read(folder, "scope") != "Device" and percent is None:
            capacity = _read(folder, "capacity")
            if capacity.isdigit():
                percent, status = min(100, int(capacity)), _read(folder, "status")
    if mains is None:                              # no charger listed: go by the battery
        mains = percent is None or status in PLUGGED
    return mains, percent


def song(metadata):
    """(title, artist) from a player's MPRIS metadata (a dict), or None."""
    if not isinstance(metadata, dict):
        return None
    title = metadata.get("xesam:title")
    artist = metadata.get("xesam:artist")
    if isinstance(artist, (list, tuple)):
        artist = ", ".join(str(a) for a in artist if a)
    if not title:
        return None
    return str(title), str(artist or "")


def plain(value):
    """A D-Bus reply's value as plain Python (PyQt hands over variants)."""
    if hasattr(value, "variant"):
        value = value.variant()
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    return value


class NowPlaying:
    """Asks the media players on the session bus, without waiting for them:
    `poll()` sends the questions and the answers land in `playing` (is any
    player playing?) and `latest` ((title, artist) of the one that is). A
    player that hangs never stalls him."""

    TIMEOUT = 400                                  # ms a player has to answer

    def __init__(self, bus=None):
        from PyQt6.QtDBus import QDBusConnection
        self.bus = bus or QDBusConnection.sessionBus()
        self.playing, self.latest = False, None
        self._round, self._answers, self._waiting = 0, {}, 0
        self._watchers = []

    def available(self):
        return self.bus.isConnected()

    def players(self):
        reply = self.bus.interface().registeredServiceNames()
        names = reply.value() if reply.isValid() else []
        return sorted(n for n in names if n.startswith(MPRIS))

    def poll(self):
        if self._waiting or not self.available():
            return                                 # the last round's still out
        from PyQt6.QtDBus import QDBusMessage, QDBusPendingCallWatcher
        players = self.players()
        if not players:
            self.playing, self.latest = False, None
            return
        self._round += 1
        self._answers, self._waiting, self._watchers = {}, len(players), []
        for name in players:
            msg = QDBusMessage.createMethodCall(name, MPRIS_PATH, "org.freedesktop.DBus.Properties", "GetAll")
            msg.setArguments([PLAYER])
            watcher = QDBusPendingCallWatcher(self.bus.asyncCall(msg, self.TIMEOUT))
            watcher.finished.connect(lambda w, n=name, r=self._round: self._answered(r, n, w))
            self._watchers.append(watcher)

    def _answered(self, round_, name, watcher):
        if round_ != self._round:
            return
        from PyQt6.QtDBus import QDBusPendingReply
        try:
            reply = QDBusPendingReply(watcher)
            answer = plain(reply.argumentAt(0)) if reply.isValid() and not reply.isError() else {}
        except Exception:                          # anything odd from a player: it's not playing
            answer = {}
        self._answers[name] = answer if isinstance(answer, dict) else {}
        self._waiting -= 1
        if self._waiting <= 0:
            self._settle()

    def _settle(self):
        self._waiting, self._watchers = 0, []
        playing = [p for _, p in sorted(self._answers.items()) if p.get("PlaybackStatus") == "Playing"]
        self.playing = bool(playing)
        self.latest = song(playing[0].get("Metadata")) if playing else None


# ── Desktop weather (Snowhush) ──────────────────────────────────────

NOTIFICATION = "_NET_WM_WINDOW_TYPE_NOTIFICATION"
SNOWHUSH_KINDS = ("snow", "leaves", "rain", "blossom")     # by the number its settings keep them under


def platform_name():
    from PyQt6.QtGui import QGuiApplication
    return QGuiApplication.platformName()


def pass_snow(widget):
    """Mark one of his see-through windows (on X11) as a notification, before
    it's first shown. Desktop weather such as Snowhush settles on normal,
    dialog and utility windows, and Qt's tool windows are utility ones: on his
    it piled up in mid-air, on the top of his box. True if it was marked."""
    if platform_name() != "xcb" or not shutil.which("xprop"):
        return False
    try:
        subprocess.run(["xprop", "-id", str(int(widget.winId())), "-f", "_NET_WM_WINDOW_TYPE", "32a",
                        "-set", "_NET_WM_WINDOW_TYPE", NOTIFICATION], timeout=2, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return False
    return True


def snowhush_running(proc="/proc"):
    try:
        pids = [p for p in os.listdir(proc) if p.isdigit()]
    except OSError:
        return False
    return any(_read(os.path.join(proc, pid), "comm").lower() == "snowhush" for pid in pids)


def snowhush_weather(proc="/proc", config=None):
    """What Snowhush is letting fall, as a set ("snow", "leaves", "rain",
    "blossom": two when it mixes them), or None when it isn't running. From
    its own settings file, read only."""
    if not snowhush_running(proc):
        return None
    config = config or os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    values = {}
    try:
        with open(os.path.join(config, "snowhush", "settings")) as f:
            for line in f:
                key, _, value = line.partition("=")
                if value.strip().isdigit():
                    values[key.strip()] = int(value)
    except OSError:
        pass
    kind = lambda n: SNOWHUSH_KINDS[n] if 0 <= n < len(SNOWHUSH_KINDS) else "snow"
    if values.get("mixed"):
        return {kind(values.get("mix0", 0)), kind(values.get("mix1", 0))}
    return {kind(values.get("mode", 0))}
