"""
How Clawd feels, as plain rules. No Qt; every call is told the time in ms.

He's forgiving: nothing here is a need you can fail. A mood only tilts what he
chooses to do, and each one passes.
"""

MINUTE = 60_000
BORED_AFTER = 10 * MINUTE  # nobody's played with him for this long
TIRED_AFTER = 90 * MINUTE  # awake this long without a nap
THROWS = 3  # thrown this often...
THROW_WINDOW = 90_000  # ...within this: grumpy
GRUMPY_FOR = 3 * MINUTE
HAPPY_FOR = 8 * MINUTE
PLAYFUL_FOR = 5 * MINUTE
PROUD_FOR = 5 * MINUTE
FORGIVE_PETTING = 1500  # ms of petting that ends a grump

# what each mood does to how likely a scene is (anything not named: unchanged)
LEANS = {
    "happy": {"dance": 3, "jump_happy": 2, "gift": 3, "garden": 1.5},
    "playful": {
        "jump": 2,
        "climb_wall": 2,
        "ceiling": 2,
        "window_jump": 2,
        "ball": 3,
        "hideseek": 2,
        "chase": 2,
    },
    "bored": {"fishing": 2.5, "taskbar": 2, "dance": 0.5},
    "sleepy": {"sleep": 4, "snooze": 4, "dance": 0.3, "jump": 0.3, "jump_happy": 0.3, "ball": 0.2},
    "grumpy": {"gift": 0, "dance": 0, "jump_happy": 0, "ball": 0.2, "hideseek": 0},
    "proud": {"dance": 2, "jump_happy": 2},
}
# scenes a mood brings with it, and how much it wants them
BRINGS = {
    "bored": {"sigh": 18, "pebble": 14},
    "grumpy": {"pout": 60},
    "proud": {"strut": 25},
}


class Mood:
    def __init__(self, now=0.0):
        self.attention = now  # the last time you did something with him
        self.rested = now  # the last time he woke up
        self.happy_until = self.playful_until = self.proud_until = -1.0
        self.grumpy_until = -1.0
        self.throws = []
        self._petted = 0.0

    def played_with(self, now):
        """You did something with him: no longer bored."""
        self.attention = now
        self.playful_until = now + PLAYFUL_FOR

    def delighted(self, now):
        """A pat, a treat, a flower taken."""
        self.attention = now
        self.happy_until = now + HAPPY_FOR

    def petted(self, now, dt):
        self.delighted(now)
        if now < self.grumpy_until:
            self._petted += dt
            if self._petted >= FORGIVE_PETTING:
                self.grumpy_until, self._petted, self.throws = -1.0, 0.0, []
                return True  # forgiven
        return False

    def thrown(self, now):
        self.attention = now
        self.throws = [t for t in self.throws if now - t < THROW_WINDOW] + [now]
        if len(self.throws) >= THROWS:
            self.grumpy_until, self.throws = now + GRUMPY_FOR, []
            self.happy_until, self._petted = -1.0, 0.0

    def proud(self, now):
        self.proud_until = now + PROUD_FOR

    def napped(self, now):
        self.rested = now

    def current(self, now, night=False):
        if now < self.grumpy_until:
            return "grumpy"
        if now < self.proud_until:
            return "proud"
        if night or now - self.rested > TIRED_AFTER:
            return "sleepy"
        if now < self.happy_until:
            return "happy"
        if now - self.attention > BORED_AFTER:
            return "bored"
        if now < self.playful_until:
            return "playful"
        return "content"


def lean(weights, mood):
    """The scene weights as someone in this mood would have them."""
    out = {k: v * LEANS.get(mood, {}).get(k, 1) for k, v in weights.items()}
    out.update(BRINGS.get(mood, {}))
    return out
