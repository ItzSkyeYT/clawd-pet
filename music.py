"""
What Clawd makes of the sound level: is something playing, is it a soft part or
a big one, and where's the beat. Plain rules over peak levels (0 to 1); no Qt,
and every call says how long went by.
"""

import math
from collections import deque

SOUND = 0.005  # a peak above this is something playing
SOFT = 0.15  # quieter than this is soft, whatever came before
LOUD = 0.55  # louder than this is a big part
SHORT, LONG = 2.5, 40.0  # seconds the two running averages look back over
DOZE_AFTER = 180.0  # soft for this long: a lullaby
SHOWTIME = 8 * 60.0  # music this long (or SONGS songs): time for the disco
SONGS = 3
DISCO_GAP = 10 * 60.0


class Ear:
    def __init__(self):
        self.heard = deque(maxlen=10)  # half seconds: was there sound?
        self.playing = False
        self.short = self.long = 0.0
        self.soft_for = 0.0  # seconds it has stayed soft
        self.beat_average, self.since_beat = 0.0, 0.0

    def half_second(self, peak):
        """One half second's level: decides whether something's playing. A ping
        isn't: it takes a few seconds to start and a couple of quiet ones to stop."""
        self.heard.append(peak > SOUND)
        if not self.playing:
            self.playing = len(self.heard) >= 8 and sum(self.heard) >= 8
        elif len(self.heard) >= 6 and sum(list(self.heard)[-6:]) <= 1:
            self.playing = False
        if not self.playing:
            self.short = self.long = self.soft_for = 0.0

    def feed(self, peak, dt):
        """A level covering the last `dt` seconds, for how energetic it is."""
        if not self.playing or peak <= SOUND:
            return
        if not self.long:
            self.short = self.long = peak
        self.short += (peak - self.short) * (1 - math.exp(-dt / SHORT))
        self.long += (peak - self.long) * (1 - math.exp(-dt / LONG))
        self.soft_for = self.soft_for + dt if self.energy() == "soft" else 0.0

    def energy(self):
        """ "soft", "medium" or "big": by loudness, and against the song so far."""
        if not self.long:
            return "medium"
        if self.short < SOFT or self.short < 0.7 * self.long:
            return "soft"
        if self.short > LOUD or (self.short > 0.25 and self.short > 1.25 * self.long):
            return "big"
        return "medium"

    def drowsy(self):
        return self.soft_for >= DOZE_AFTER

    def beat(self, peak, dt):
        """Is this a beat? A jump above the recent level, not too soon after the
        last; and one every so often even in a flat stretch. Without a level
        (nothing to measure), a steady pulse."""
        self.since_beat += dt
        if peak is None:
            hit = self.since_beat >= 0.48
        else:
            hit = peak > max(0.02, self.beat_average * 1.25) and self.since_beat >= 0.28
            self.beat_average += (peak - self.beat_average) * min(1.0, dt * 3)
            hit = hit or self.since_beat >= 1.2
        if hit:
            self.since_beat = 0.0
        return hit


def title_line(title, artist, width=44):
    """A song as he says it, cut to fit the bubble; None if there's no title."""
    title, artist = (title or "").strip(), (artist or "").strip()
    if not title:
        return None
    text = f"{title} - {artist}" if artist else title
    if len(text) > width:
        text = text[: width - 3].rstrip() + "..."
    return f"♪ {text}"
