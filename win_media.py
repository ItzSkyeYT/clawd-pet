"""
The name of what's playing, as Windows' own media controls report it (the same
as the volume flyout shows). Read only when asked, kept in memory, never saved
or sent anywhere. Needs the winrt packages; without them there are no names.
"""

import asyncio
import threading

try:
    from winrt.windows.foundation import collections as _collections  # noqa: F401
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as Manager,
        GlobalSystemMediaTransportControlsSessionPlaybackStatus as Status,
    )
except ImportError:
    Manager = Status = None


async def read():
    """(title, artist) of what's playing now, or None."""
    manager = await Manager.request_async()
    current = manager.get_current_session()
    sessions = ([current] if current is not None else []) + list(manager.get_sessions())
    for session in sessions:
        if session.get_playback_info().playback_status == Status.PLAYING:
            info = await session.try_get_media_properties_async()
            return info.title, info.artist
    return None


class NowPlaying:
    """Asks on a thread of its own, so a slow player never stalls him. `latest`
    holds the last answer."""

    def __init__(self, reader=read):
        self.reader = reader
        self.latest = None
        self.thread = None

    @staticmethod
    def available():
        return Manager is not None

    def poll(self):
        if self.thread is not None and self.thread.is_alive():
            return
        self.thread = threading.Thread(target=self._ask, daemon=True)
        self.thread.start()

    def _ask(self):
        try:
            self.latest = asyncio.run(self.reader())
        except Exception:  # whatever a player or Windows throws: no name, no harm
            self.latest = None
