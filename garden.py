"""
Clawd's flower bed, as plain rules: what grows, what it needs and which flowers
you've been given. No Qt and no clock of its own (every call is told the time,
in seconds), so it can be tested by saying how long went by.

Flowers never die: a thirsty one droops and stops growing until it's watered.
"""

import random

SLOTS = 5
GROW = 45 * 60  # seconds of watered growth from seed to bloom
THIRST = 60 * 60  # a full watering lasts this long...
DROOP = 0.25  # ...and below this much water a flower droops
WEED_EVERY = 40 * 60  # on average, a new weed
MAX_WEEDS = 3
AWAY_CAP = (
    24 * 60 * 60
)  # the most time that passes at once (closed for a week: still fine)
STAGES = ("seed", "sprout", "bud", "bloom")

# name: how often a seed turns out to be it
COLOURS = {
    "pink": 22,
    "purple": 22,
    "red": 18,
    "yellow": 18,
    "white": 14,
    "blue": 3,
    "gold": 2,
    "rainbow": 1,
}
RARE = ("blue", "gold", "rainbow")


class Garden:
    def __init__(self, now, rng=random):
        self.rng = rng
        self.at = now
        # a new bed starts part grown, so there's something to see straight away
        self.slots = [self._plant(stage) for stage in (3, 2, 1, 0, 2)]
        self.weeds = []  # which gaps between the flowers have one
        self.collection = {}  # colour: how many you've been given
        self.sessions = 0  # focus sessions finished

    def _plant(self, stage=0, colour=None):
        colour = colour or self.rng.choices(list(COLOURS), list(COLOURS.values()))[0]
        return {"colour": colour, "growth": stage * GROW / 3, "water": 1.0}

    def tick(self, now):
        """Let the time since the last call go by."""
        left = min(max(0.0, now - self.at), AWAY_CAP)
        self.at = now
        while left > 0:
            step = min(left, 60.0)
            left -= step
            pace = 0.5 if self.weeds else 1.0  # weeds crowd them
            for slot in self.slots:
                if slot["water"] > DROOP:
                    slot["growth"] = min(GROW, slot["growth"] + step * pace)
                slot["water"] = max(0.0, slot["water"] - step / THIRST)
            free = [i for i in range(SLOTS + 1) if i not in self.weeds]
            if len(self.weeds) < MAX_WEEDS and self.rng.random() < step / WEED_EVERY:
                self.weeds.append(self.rng.choice(free))

    def stage(self, i):
        return min(3, int(self.slots[i]["growth"] * 3 / GROW + 1e-6))

    def droops(self, i):
        return self.slots[i]["water"] <= DROOP

    def thirsty(self):
        return any(s["water"] < 0.5 for s in self.slots)

    def needs_care(self):
        return self.thirsty() or bool(self.weeds)

    def water(self):
        for slot in self.slots:
            slot["water"] = 1.0

    def weed(self):
        """Pull one weed; which gap it was in, or None if there are none."""
        return self.weeds.pop() if self.weeds else None

    def blooms(self):
        return [i for i in range(SLOTS) if self.stage(i) == 3]

    def pick(self):
        """Cut a bloom (a rare one first), leaving a new seed. Its colour, or None."""
        blooms = self.blooms()
        if not blooms:
            return None
        rare = [i for i in blooms if self.slots[i]["colour"] in RARE]
        i = self.rng.choice(rare or blooms)
        colour = self.slots[i]["colour"]
        self.slots[i] = self._plant()
        return colour

    def sow_rare(self):
        """A lucky find: the youngest plant starts again as a rare seed."""
        i = min(range(SLOTS), key=lambda k: self.slots[k]["growth"])
        self.slots[i] = self._plant(colour=self.rng.choice(RARE))
        return self.slots[i]["colour"]

    def reward(self):
        """A finished focus session: the flower nearest to blooming blooms, or if
        they all are, one more for your collection. (its colour, did one bloom)"""
        self.sessions += 1
        growing = [i for i in range(SLOTS) if self.stage(i) < 3]
        if growing:
            slot = self.slots[max(growing, key=lambda i: self.slots[i]["growth"])]
            slot.update(growth=GROW, water=1.0)
            return slot["colour"], True
        colour = self._plant()["colour"]
        self.collect(colour)
        return colour, False

    def collect(self, colour):
        self.collection[colour] = self.collection.get(colour, 0) + 1

    def state(self):
        return {
            "at": self.at,
            "slots": self.slots,
            "weeds": self.weeds,
            "collection": self.collection,
            "sessions": self.sessions,
        }

    @classmethod
    def restore(cls, data, now, rng=random):
        """The garden saved by state(); a fresh one if that can't be made sense of."""
        garden = cls(now, rng)
        try:
            slots = [
                {
                    "colour": s["colour"] if s["colour"] in COLOURS else "pink",
                    "growth": min(GROW, max(0.0, float(s["growth"]))),
                    "water": min(1.0, max(0.0, float(s["water"]))),
                }
                for s in data["slots"]
            ]
            weeds = [int(w) for w in data["weeds"] if 0 <= int(w) <= SLOTS]
            collection = {
                k: int(v) for k, v in data["collection"].items() if k in COLOURS
            }
            at = float(data["at"])
            sessions = int(data.get("sessions", 0))
        except (KeyError, TypeError, ValueError, AttributeError):
            return garden
        if len(slots) != SLOTS:
            return garden
        garden.slots, garden.weeds = slots, weeds[:MAX_WEEDS]
        garden.collection, garden.at = collection, at
        garden.sessions = sessions
        garden.tick(now)
        return garden
