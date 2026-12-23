"""
Clawd's life beyond the upstream scenes: a flower bed he looks after, toys,
garden visitors and rain, moods with a little speech bubble, dancing to
whatever's playing, and noticing the battery.

Everything that sits around (the flower bed, ball, cookie, visitors, rain) lives
only on a clear desktop: the moment a window is on screen it's gone from view.
Clawd himself roams as always.

`Playtime` holds the state and the desktop things; `PlayScenes` is mixed into
the pet and holds what he does with them. Nothing here happens on its own until
Playtime.start() (the app calls it; a bare pet in a test stays as upstream).
"""

import linux_desktop as lds
import json
import math
import random
import runpy
import time
from collections import deque

from PyQt6.QtCore import QObject, QPoint, QRect, QRectF, Qt, QTimer
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import QApplication, QDialog, QGridLayout, QLabel, QWidget

import garden as gd
import moods as md
import music as mu

TICK = 16
FRAME = 33  # ms between steps of things that move on their own
SAY_AGAIN = 5 * 60_000  # a mood that lasts is mentioned again this often
GIFT_GAP = 30 * 60_000
# what he'll drop when something new calls for him
FREE = (
    "idle",
    "walk",
    "wave",
    "jump",
    "jump_happy",
    "dance",
    "sparkler",
    "laptop",
    "yawn",
    "sigh",
    "pebble",
    "taskbar",
    "confused",
    "fishing",
    "strut",
)
SCENES = [
    "garden",
    "gift",
    "ball",
    "snack",
    "hideseek",
    "fishing",
    "chase",
    "rain",
    "groove",
    "confused",
    "sigh",
    "pebble",
    "pout",
    "strut",
    "charged",
    "study",
    "band",
    "disco",
    "lullaby",
]
MUSIC_SCENES = ("study", "groove", "band", "disco", "lullaby")
MUSIC_STYLES = {  # what he does while something plays
    "auto": "Study beside me when windows are open, dance on the desktop",
    "study": "Always study quietly",
    "dance": "Always dance",
}
FOCUS_MINUTES = (10, 25, 50)
TOLD_LEVEL = 0.3  # a player says it's playing, but there's no level to read (Linux): this
ASK_PLAYERS = 2000  # ms between asking the players, there
LABELS = {
    "garden": "Look after the flowers",
    "gift": "Bring me a flower",
    "ball": "Throw him a ball",
    "snack": "Give him a cookie",
    "hideseek": "Play hide and seek",
    "fishing": "Go fishing",
    "chase": "Chase a butterfly",
    "rain": "Rain on the garden",
    "groove": "Dance to the music",
    "confused": "Wonder what you're doing",
    "sigh": "Be bored",
    "pebble": "Kick a pebble",
    "pout": "Sulk",
    "strut": "Show off",
    "charged": "Plugged back in",
    "study": "Study beside me",
    "band": "Play in a band",
    "disco": "Disco!",
    "lullaby": "Lullaby",
}
TOYS = ["ball", "snack", "hideseek", "fishing"]
SAYS = {"bored": "i'm bored...", "grumpy": "hmph!"}
CONFUSED = [
    "what's this?",
    "huh?",
    "so many words...",
    "are we working?",
    "ooh, buttons",
    "which one's me?",
]


def image(rows, palette):
    """A grid of palette keys as an image, a pixel a cell."""
    img = QImage(len(rows[0]), len(rows), QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key != ".":
                img.setPixelColor(x, y, QColor(palette[key]))
    return img


def spot(colour):
    """A pool of coloured light on the floor."""
    img = QImage(30, 8, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    p = QPainter(img)
    p.setPen(Qt.PenStyle.NoPen)
    for inset, alpha in ((0, 55), (4, 55), (9, 60)):
        fill = QColor(colour)
        fill.setAlpha(alpha)
        p.setBrush(fill)
        p.drawEllipse(inset, inset // 3, 30 - 2 * inset, 8 - 2 * (inset // 3))
    p.end()
    return img


class Art:
    """sprites/playthings.py, drawn."""

    def __init__(self, path):
        a = self.raw = runpy.run_path(path)
        green = a["GREEN"]
        self.flowers = {}  # (colour, stage, drooping) -> image
        for colour, petals in a["FLOWERS"].items():
            for droop, grids in ((False, a["STAGES"]), (True, a["DROOPING"])):
                for stage, rows in enumerate(grids):
                    img = image(rows, {**green, **petals})
                    if colour == "rainbow":
                        self._stripe(img, rows, a["RAINBOW_ROWS"])
                    self.flowers[colour, stage, droop] = img
        self.planter = image(a["PLANTER"]["rows"], a["PLANTER"]["palette"])
        self.weed = image(a["WEED"]["rows"], a["WEED"]["palette"])
        self.props = {}  # held and worn things, added to the pet's own
        for name, key in (("fun_can", "CAN"), ("fun_phones", "HEADPHONES")):
            self.props[name] = image(a[key]["rows"], a[key]["palette"])
        self.props["fun_can_left"] = self.props["fun_can"].mirrored(True, False)
        for name, c in a["CATCH"].items():
            self.props[f"fun_{name}"] = image(c["rows"], c["palette"])
        for colour, petals in a["FLOWERS"].items():
            self.props[f"fun_flower_{colour}"] = self.flowers[colour, 3, False]
            self.props[f"fun_worn_{colour}"] = image(
                a["WORN_FLOWER"], {"P": petals["P"], "C": petals["C"]}
            )
        for k, bob in enumerate((0, 1, 3)):
            self.props[f"fun_rod_{k}"] = rod(bob)
        for name, keys in (
            ("cookie", "COOKIE"),
            ("butterfly", "BUTTERFLY"),
            ("bee", "BEE"),
            ("snail", "SNAIL"),
        ):
            setattr(
                self, name, [image(f, a[keys]["palette"]) for f in a[keys]["frames"]]
            )
        for name, key in (
            ("fun_guitar", "GUITAR"),
            ("fun_drums", "DRUMS"),
            ("fun_stick", "STICK"),
            ("fun_mic", "MIC"),
        ):
            self.props[name] = image(a[key]["rows"], a[key]["palette"])
        self.props["fun_stick_r"] = self.props["fun_stick"].mirrored(True, False)
        self.disco = [image(f, a["DISCO"]["palette"]) for f in a["DISCO"]["frames"]]
        self.lights = [spot(colour) for colour in a["LIGHTS"]]
        self.ball = image(a["BALL"]["rows"], a["BALL"]["palette"])
        self.cloud = image(a["CLOUD"]["rows"], a["CLOUD"]["palette"])
        self.glyphs = {
            name: image(rows, {"#": colour})
            for name, (rows, colour) in a["GLYPHS"].items()
        }

    @staticmethod
    def _stripe(img, rows, colours):
        petals = [y for y, r in enumerate(rows) if "P" in r or "p" in r]
        for y in petals:
            for x, key in enumerate(rows[y]):
                if key in "Pp":
                    img.setPixelColor(
                        x, y, QColor(colours[(y - petals[0]) % len(colours)])
                    )

    def garden(self, g, sway=0):
        """The flower bed as it is now; `sway` leans the flowers with the music."""
        pw, ph = self.planter.width(), self.planter.height()
        img = QImage(pw, ph + 12, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(0)
        p = QPainter(img)
        p.drawImage(0, 12, self.planter)
        for i, slot in enumerate(g.slots):
            flower = self.flowers[slot["colour"], g.stage(i), g.droops(i)]
            for part, dx in (((0, 0, 7, 6), sway), ((0, 6, 7, 6), 0)):  # heads move
                p.drawImage(3 + 7 * i + dx, 1 + part[1], flower, *part)
        for gap in g.weeds:
            p.drawImage(min(pw - 5, 7 * gap), 9, self.weed)
        p.end()
        return img


def rod(bob):
    """His fishing rod and line: from his right hand up and out, then down past
    his feet; `bob` is how far the float has dipped. Cells (21, -3) onward."""
    img = QImage(15, 29, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(0)
    for k in range(12):  # the rod
        img.setPixelColor(1 + k, 11 - k, QColor("#7a4a30"))
    for y in range(0, 23 + bob):  # the line
        img.setPixelColor(13, y, QColor("#d1cfc5"))
    for dy, colour in ((0, "#e8545a"), (1, "#e8545a"), (2, "#faf9f5")):
        for x in (12, 13, 14):
            img.setPixelColor(x, min(28, 23 + bob + dy), QColor(colour))
    return img


class Thing(QWidget):
    """Something that sits on the desktop. Drawn from cells at his scale; you can
    click it or drag it. Playtime shows it only while the desktop is clear."""

    def __init__(self, click=None, drag=None, dropped=None, through=False):
        flags = (
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
            | Qt.WindowType.X11BypassWindowManagerHint
        )
        if through:  # only to look at: clicks go to what's behind
            flags |= Qt.WindowType.WindowTransparentForInput
        super().__init__(None, flags)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        lds.pass_snow(self)  # desktop weather falls past it, not onto its box
        self.click, self.drag, self.dropped = click, drag, dropped
        self.cells, self.scale, self.held = None, 1, False
        self._press = None
        self._trail = []

    def draw(self, cells, scale):
        self.cells, self.scale = cells, scale
        size = (cells.width() * scale, cells.height() * scale)
        if (self.width(), self.height()) != size:
            self.setFixedSize(*size)
        self.update()

    def paintEvent(self, _event):
        if self.cells is not None:
            p = QPainter(self)
            p.drawImage(self.rect(), self.cells)
            p.end()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            at = e.globalPosition().toPoint()
            self._press = (at, at - self.pos())
            self._trail = [(time.monotonic(), at)]
        e.accept()

    def mouseMoveEvent(self, e):
        if self._press is None:
            return
        at = e.globalPosition().toPoint()
        if not self.held and (at - self._press[0]).manhattanLength() > 5:
            self.held = True
        if self.held:
            self._trail = (self._trail + [(time.monotonic(), at)])[-30:]
            if self.drag is not None:
                to = at - self._press[1]
                self.drag(to.x(), to.y())

    def mouseReleaseEvent(self, e):
        if self._press is None or e.button() != Qt.MouseButton.LeftButton:
            return
        self._press = None
        if not self.held:
            if self.click is not None:
                self.click()
            return
        self.held = False
        at, now = e.globalPosition().toPoint(), time.monotonic()
        t0, p0 = next(((t, p) for t, p in self._trail if now - t <= 0.1), (now, at))
        dt = max(now - t0, 0.02)
        if self.dropped is not None:
            self.dropped((at.x() - p0.x()) / dt, (at.y() - p0.y()) / dt)


class Bubble(QWidget):
    """A little speech bubble over his head, gone after a few seconds."""

    PAD, TAIL = 8, 7

    def __init__(self):
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
            | Qt.WindowType.X11BypassWindowManagerHint
            | Qt.WindowType.WindowTransparentForInput,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        lds.pass_snow(self)  # desktop weather falls past it, not onto its box
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.text, self.left = "", 0.0
        self.words = QFont("Segoe UI", 9, QFont.Weight.DemiBold)

    def say(self, text, ms):
        self.text, self.left = text, ms
        m = QFontMetrics(self.words)
        self.setFixedSize(
            m.horizontalAdvance(text) + 2 * self.PAD + 4,
            m.height() + self.PAD + self.TAIL + 4,
        )
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        box = QRectF(1, 1, self.width() - 2, self.height() - self.TAIL - 2)
        shape = QPainterPath()
        shape.addRoundedRect(box, 8, 8)
        tail = QPainterPath()
        mid = box.center().x()
        tail.moveTo(mid - 6, box.bottom() - 1)
        tail.lineTo(mid, box.bottom() + self.TAIL)
        tail.lineTo(mid + 6, box.bottom() - 1)
        p.setPen(QPen(QColor("#2a2433"), 1.6))
        p.setBrush(QColor("#faf9f5"))
        p.drawPath(shape.united(tail))
        p.setFont(self.words)
        p.setPen(QColor("#2a2433"))
        p.drawText(box, Qt.AlignmentFlag.AlignCenter, self.text)
        p.end()


class FlowerBook(QDialog):
    """Every kind of flower, and how many he's given you."""

    def __init__(self, fun):
        super().__init__(None)
        self.setWindowTitle("Clawd's flower collection")
        grid = QGridLayout(self)
        grid.setHorizontalSpacing(22)
        have = fun.garden.collection
        self.labels = {}
        for k, colour in enumerate(gd.COLOURS):
            row, col = divmod(k, 4)
            picture = QLabel()
            img = fun.art.flowers[colour, 3, False].scaled(7 * 7, 12 * 7)
            if colour not in have:  # a shadow until you have one
                p = QPainter(img)
                p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
                p.fillRect(img.rect(), QColor(120, 115, 135, 110))
                p.end()
            picture.setPixmap(QPixmap.fromImage(img))
            name = colour.capitalize() + (" ★" if colour in gd.RARE else "")
            count = f"× {have[colour]}" if colour in have else "not yet"
            text = self.labels[colour] = QLabel(f"{name}\n{count}")
            for widget, at in ((picture, 2 * row), (text, 2 * row + 1)):
                widget.setAlignment(Qt.AlignmentFlag.AlignHCenter)
                grid.addWidget(widget, at, col)
        total = QLabel(
            f"{sum(have.values())} flowers from Clawd · {len(have)} of "
            f"{len(gd.COLOURS)} kinds · ★ rare"
        )
        total.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        grid.addWidget(total, 4, 0, 1, 4)


class Playtime(QObject):
    """What's going on around him: the garden and other things on the desktop,
    his mood, the music and the battery."""

    def __init__(self, pet, art_path, areas):
        super().__init__()
        self.pet, self.art_path, self.areas = pet, art_path, areas
        self.live = False  # things happen on their own only once started
        self.clock = time.time
        self.power = self.meter = None  # what to ask about the battery and sound
        self.raiser = None  # puts him back above a thing just shown
        self._art = self._garden = self._planter_drawn = None
        self.mood = md.Mood()
        self.things = {}
        self.bubble = None
        self.holding = self.waiting_gift = self.worn = None
        self.worn_until = 0.0
        self.taken = self.found = self.peeking = False
        self.sulk = False  # just got grumpy: he'll turn his back
        self.idle_toys = {"ball": 0, "cookie": 0}  # seconds left lying about
        self.book = None
        self.headphones = False
        self.ball = self.cookie = self.visitor = None  # dicts of where they are
        self.meals = []
        self.rain_left = 0.0
        self.low_battery, self.on_ac, self.charged = False, None, False
        self.ear = mu.Ear()
        self.media = None  # asks Windows (or, on Linux, the players) the song's name
        self._ask_in = 0.0
        self.song, self.songs_heard, self.music_for = None, 0, 0
        self.last_music = None
        self.disco_left = self.disco_t = 0.0
        self.last_disco = -1e12
        self.focus = None  # a focus session: ms left, its length, when last counted
        self.sway = 0
        self.last_gift = 0.0
        self._said = (None, -1e12)
        self._due = {
            "sound": 0.0,
            "second": 0.0,
            "sway": 0.0,
            "song": 0.0,
            "power": 30_000.0,
            "save": 0.0,
        }
        self.mover = QTimer(self)
        self.mover.timeout.connect(lambda: self.animate(FRAME))

    # ── Getting going ─────────────────────────────────────────────

    def start(self, power=None, meter=None, media=None):
        self.live = True
        self.power, self.meter, self.media = power, meter, media
        self.mood = md.Mood(self.pet.now)
        self.last_gift = self.pet.now
        self.ready()
        self.check_power()
        self.sync()

    @property
    def art(self):
        if self._art is None:
            self._art = Art(self.art_path)
        return self._art

    def ready(self):
        """Hand the pet the pictures of what he holds, wears and throws about."""
        self.pet.sp.props.update(self.art.props)
        self.pet.sp.glyphs.update(self.art.glyphs)

    @property
    def garden(self):
        if self._garden is None:
            saved = None
            if self.pet.settings is not None:
                try:
                    saved = json.loads(self.pet.settings.value("garden") or "null")
                except (TypeError, ValueError):
                    pass
            now = self.clock()
            self._garden = gd.Garden.restore(saved, now) if saved else gd.Garden(now)
        return self._garden

    def save(self):
        if self.pet.settings is not None and self._garden is not None:
            self.pet.settings.setValue("garden", json.dumps(self._garden.state()))

    def close(self):
        self.save()
        self.mover.stop()
        for thing in self.things.values():
            thing.hide()
        if self.bubble is not None:
            self.bubble.hide()

    # ── The desktop ───────────────────────────────────────────────

    def home(self):
        """The screen the garden is on."""
        return self.areas()[0]

    def floor(self):
        return self.home().top() + self.home().height()

    def scale(self):
        return self.pet._true_scale or self.pet.scale

    def desktop_clear(self):
        """Is there nothing on the garden's screen but the desktop?"""
        a = self.home()
        return not any(
            a.intersects(QRect(int(w["x"]), int(w["y"]), int(w["w"]), int(w["h"])))
            for w in self.pet.window_list
        )

    def shown(self):
        return self.desktop_clear() and self.pet.isVisible()

    def thing(self, name, **handlers):
        if name not in self.things:
            self.things[name] = Thing(**handlers)
        return self.things[name]

    def drop_thing(self, name):
        thing = self.things.pop(name, None)
        if thing is not None:
            thing.hide()
            thing.deleteLater()

    def sync(self):
        """Show the desktop's things, or put them out of sight."""
        if self.live and self.pet.prefs["garden"]:
            self.draw_planter()
        elif "planter" in self.things and not self.pet.prefs["garden"]:
            self.drop_thing("planter")
        clear, appeared = self.shown(), False
        for thing in self.things.values():
            if clear and not thing.isVisible():
                thing.show()
                appeared = True
            elif not clear and thing.isVisible():
                thing.held, thing._press = False, None
                thing.hide()
        if appeared and self.raiser is not None:
            self.raiser(int(self.pet.winId()))  # he stays in front of them
        if self.pet.bed is not None and not self.bed_ok():
            self.pet._leave_bed()

    def windows_changed(self):
        if self.live:
            self.sync()

    def bed_ok(self):
        return not self.live or self.desktop_clear()

    # ── The flower bed ────────────────────────────────────────────

    def planter(self):
        """The flower bed's thing, made if need be."""
        self.draw_planter()
        return self.things["planter"]

    def draw_planter(self):
        g, s = self.garden, self.scale()
        new = "planter" not in self.things
        thing = self.thing(
            "planter",
            click=self.water,
            drag=self._drag_planter,
            dropped=lambda *_: self._planter_moved(),
        )
        look = (
            s,
            tuple(
                (x["colour"], g.stage(i), g.droops(i)) for i, x in enumerate(g.slots)
            ),
            tuple(g.weeds),
            self.sway,
        )
        if new or look != self._planter_drawn:
            self._planter_drawn = look
            thing.draw(self.art.garden(g, self.sway), s)
            a = self.home()
            x = None
            if self.pet.settings is not None:
                x = self.pet.settings.value("garden_x")
            x = a.left() + a.width() * 0.66 if x is None else float(x)
            if not new:
                x = thing.x()
            self._place_planter(x)

    def _place_planter(self, x):
        thing, a = self.things["planter"], self.home()
        x = min(max(x, a.left()), a.left() + a.width() - thing.width())
        thing.move(int(x), self.floor() - thing.height())

    def _drag_planter(self, x, _y):
        self._place_planter(x)

    def _planter_moved(self):
        if self.pet.settings is not None:
            self.pet.settings.setValue("garden_x", self.things["planter"].x())
        if self.waiting_gift:
            self.leave_flower(self.waiting_gift)

    def water(self):
        self.garden.water()
        self.interacted()
        self.draw_planter()
        self.save()
        self.say("ahh, thanks!", 2200)

    # ── Flowers for you ───────────────────────────────────────────

    def take(self):
        """You took the flower he's holding."""
        if self.holding:
            self._collect(self.holding)
            self.holding = None

    def _collect(self, colour):
        self.garden.collect(colour)
        self.mood.delighted(self.pet.now)
        self.save()

    def leave_flower(self, colour):
        """Nobody took it: it's left by the garden, for you to click."""
        if self.waiting_gift and self.waiting_gift != colour:
            self._collect(self.waiting_gift)  # never lost
        self.waiting_gift = colour
        planter = self.planter()
        thing = self.thing("gift", click=self._take_left)
        s = self.scale()
        thing.draw(self.art.flowers[colour, 3, False], s)
        a = self.home()
        x = planter.x() - thing.width() - 2 * s
        if x < a.left():
            x = planter.x() + planter.width() + 2 * s
        thing.move(int(x), self.floor() - thing.height())
        self.sync()

    def _take_left(self):
        if self.waiting_gift:
            self._collect(self.waiting_gift)
            self.say(f"a {self.waiting_gift} one for you!", 2500)
            self.waiting_gift = None
            self.drop_thing("gift")

    def wear(self, colour, ms=10 * 60_000):
        self.worn, self.worn_until = colour, self.pet.now + ms

    # ── Toys ──────────────────────────────────────────────────────

    def toss(self, x, y, vx=0.0):
        s = self.scale()
        self.ball = {"x": x, "y": y, "vx": vx, "vy": 0.0, "rest": 0.0}
        thing = self.thing("ball", drag=self._drag_ball, dropped=self._throw_ball)
        thing.draw(self.art.ball, s)
        thing.move(int(x), int(y))
        self.sync()
        self.moving()

    def _drag_ball(self, x, y):
        if self.ball:
            self.ball.update(x=x, y=min(y, self.floor() - 8 * self.scale()), rest=0.0)
            self.things["ball"].move(int(self.ball["x"]), int(self.ball["y"]))
            self.interacted()

    def _throw_ball(self, vx, vy):
        if self.ball:
            limit = 500 * self.scale()
            self.ball.update(
                vx=max(-limit, min(limit, vx)),
                vy=max(-limit, min(limit, vy)),
                rest=0.0,
            )
            self.moving()

    def kick(self, vx, vy):
        if self.ball:
            self.ball.update(vx=vx, vy=vy, rest=0.0)
            self.moving()

    def drop_cookie(self, x, y):
        s = self.scale()
        self.cookie = {"x": x, "y": y, "vy": 0.0, "bites": 0, "rest": 0.0}
        thing = self.thing("cookie", drag=self._drag_cookie, dropped=lambda *_: None)
        thing.draw(self.art.cookie[0], s)
        thing.move(int(x), int(y))
        self.sync()
        self.moving()

    def _drag_cookie(self, x, y):
        if self.cookie:
            self.cookie.update(x=x, y=min(y, self.floor() - 7 * self.scale()), vy=0.0)
            self.things["cookie"].move(int(x), int(self.cookie["y"]))
            self.moving()

    def full(self):
        self.meals = [t for t in self.meals if self.pet.now - t < 10 * 60_000]
        return len(self.meals) >= 3

    def bite(self):
        """A bite of the cookie; True when it's all gone."""
        if not self.cookie:
            return True
        self.cookie["bites"] += 1
        self.mood.delighted(self.pet.now)
        if self.cookie["bites"] >= 3:
            self.meals.append(self.pet.now)
            self.cookie = None
            self.drop_thing("cookie")
            return True
        self.things["cookie"].draw(self.art.cookie[self.cookie["bites"]], self.scale())
        return False

    # ── Visitors and weather ──────────────────────────────────────

    def visit(self, kind=None):
        """A butterfly, a bee or a snail drops by the garden."""
        kind = kind or random.choices(("butterfly", "bee", "snail"), (6, 3, 2))[0]
        planter, s = self.planter(), self.scale()
        self.drop_thing("visitor")
        self.visitor = {
            "kind": kind,
            "t": 0.0,
            "life": 90_000 if kind == "snail" else 30_000,
            "phase": random.uniform(0, 6),
            "way": random.choice((-1, 1)),
            "x": planter.x() + planter.width() / 2,
            "shooed": False,
        }
        thing = self.thing("visitor", click=self.shoo)
        thing.draw(getattr(self.art, kind)[0], s)
        self._move_visitor(0)
        self.sync()
        self.moving()

    def shoo(self):
        if self.visitor and self.visitor["kind"] != "snail":
            self.visitor["shooed"] = True
            self.visitor["life"] = min(self.visitor["life"], self.visitor["t"] + 2500)

    def _move_visitor(self, dt):
        v, thing = self.visitor, self.things.get("visitor")
        planter, s = self.things.get("planter"), self.scale()
        if v is None or thing is None or planter is None:
            return
        v["t"] += dt
        t = v["t"] / 1000
        frames = getattr(self.art, v["kind"])
        if v["kind"] == "snail":
            v["x"] += v["way"] * 1.2 * s * dt / 1000
            x, y = v["x"], self.floor() - frames[0].height() * s
            frame = int(t * 1.5) % 2
            img = frames[frame] if v["way"] > 0 else frames[frame].mirrored(True, False)
        else:
            cx = planter.x() + planter.width() / 2
            x = cx + 24 * s * math.sin(t * 0.8 + v["phase"])
            y = planter.y() - 6 * s + 7 * s * math.sin(t * 1.9 + v["phase"])
            if v["shooed"]:
                y -= (2500 - max(0, v["life"] - v["t"])) / 1000 * 40 * s
            frame = int(v["t"] / 140) % 2
            img = frames[frame]
            y += self.sway * 2 * s  # bobbing in time
        if thing.cells is None or thing.cells.cacheKey() != img.cacheKey():
            thing.draw(img, s)
        thing.move(int(x), int(y))
        if v["t"] >= v["life"]:
            self.visitor = None
            self.drop_thing("visitor")

    def rain(self, ms=20_000):
        planter, s = self.planter(), self.scale()
        self.rain_left = ms
        thing = self.thing("rain")
        self._draw_rain()
        thing.move(
            int(planter.x() + planter.width() / 2 - thing.width() / 2),
            int(planter.y() - 24 * s),
        )
        self.sync()
        self.moving()

    def _draw_rain(self):
        cloud = self.art.cloud
        img = QImage(cloud.width(), 36, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(0)
        p = QPainter(img)
        p.drawImage(0, 0, cloud)
        shift = int(self.rain_left / 90)
        for k, x in enumerate(range(3, cloud.width() - 3, 4)):
            y = 9 + (k * 7 - shift) % 25
            p.fillRect(x, y, 1, 2, QColor(self.art.raw["DROP"]))
        p.end()
        self.things["rain"].draw(img, self.scale())

    # ── Things that move on their own ─────────────────────────────

    def moving(self):
        if not self.mover.isActive():
            self.mover.start(FRAME)

    def animate(self, dt):
        """One step of everything that moves; stops the timer when all's still."""
        busy = False
        s, floor, a = self.scale(), self.floor(), self.home()
        sec = dt / 1000
        b = self.ball
        if b is not None:
            thing = self.things["ball"]
            size = thing.height()
            if not thing.held and b["rest"] < 500:
                b["vy"] += 220 * s * sec
                b["x"] += b["vx"] * sec
                b["y"] += b["vy"] * sec
                if b["y"] >= floor - size:
                    b["y"] = floor - size
                    if b["vy"] > 18 * s:  # a bounce
                        b["vy"] *= -0.62
                        b["vx"] *= 0.9
                    else:  # rolling to a stop
                        b["vy"] = 0.0
                        b["vx"] *= math.exp(-1.2 * sec)
                lo, hi = a.left(), a.left() + a.width() - size
                if not lo <= b["x"] <= hi:
                    b["x"] = min(max(b["x"], lo), hi)
                    b["vx"] = -b["vx"] * 0.7
                still = b["y"] >= floor - size - 1 and abs(b["vx"]) < 3 * s
                b["rest"] = b["rest"] + dt if still and not b["vy"] else 0.0
                thing.move(int(b["x"]), int(b["y"]))
                busy = True
        c = self.cookie
        if c is not None:
            thing = self.things["cookie"]
            bottom = floor - thing.height()
            if not thing.held and c["y"] < bottom:
                c["vy"] += 220 * s * sec
                c["y"] = min(bottom, c["y"] + c["vy"] * sec)
                thing.move(int(c["x"]), int(c["y"]))
                busy = True
        if self.visitor is not None and self.shown():
            self._move_visitor(dt)
            busy = True
        if self.rain_left > 0:
            before = int(self.rain_left / 90)
            self.rain_left -= dt
            if self.rain_left <= 0:
                self.drop_thing("rain")
                self.garden.water()
                self.sync()
            elif int(self.rain_left / 90) != before and self.shown():
                self._draw_rain()
            busy = True
        if self.disco_left > 0:
            self._move_disco(dt)
            busy = True
        if not busy:
            self.mover.stop()

    # ── Feelings, sound, power ────────────────────────────────────

    def say(self, text, ms=4000):
        if not self.pet.isVisible() or self.pet.offscreen:
            return
        if self.bubble is None:
            self.bubble = Bubble()
        self.bubble.say(text, ms)
        self._place_bubble()
        self.bubble.show()

    def _place_bubble(self):
        pet, b = self.pet, self.bubble
        left, right = pet.box_span()
        top = pet.y + pet.home_px.y() - pet.lift * pet.scale
        if pet.frame[1].startswith(("upside_", "ceil_")):
            top += pet.ih * pet.scale + b.height() + 2 * pet.scale
        else:
            top -= (9 if pet.hat() else 3) * pet.scale
        geo = pet.screen_geometry()
        x = (left + right) / 2 - b.width() / 2
        x = min(max(x, geo.left()), geo.left() + geo.width() - b.width())
        to = QPoint(int(x), int(max(geo.top(), top - b.height())))
        if b.pos() != to:
            b.move(to)

    def bubble_report(self):
        """What the bubble says, for the status report: never a song's name."""
        if self.bubble is None or not self.bubble.isVisible():
            return None
        return "♪" if self.bubble.text.startswith("♪") else self.bubble.text

    def current_mood(self):
        night = self.pet.prefs["day_cycle"] and self.pet.is_night()
        return self.mood.current(self.pet.now, night)

    def interacted(self):
        self.mood.played_with(self.pet.now)

    def petted(self, dt):
        if self.live and self.mood.petted(self.pet.now, dt):
            self.say("okay, friends again", 2500)
            if self.pet.action == "pout":
                self.pet.start("jump_happy", manual=True)

    def thrown(self):
        if not self.live:
            return
        was = self.current_mood()
        self.mood.thrown(self.pet.now)
        if self.current_mood() == "grumpy" and was != "grumpy":
            self.sulk = True

    def worked(self, ms):
        if self.live and ms >= 5 * md.MINUTE:
            self.mood.proud(self.pet.now)

    def pace(self):
        return 0.55 if self.low_battery else 1.0

    def check_power(self):
        if self.power is None or not self.pet.prefs["battery"]:
            self.low_battery = False
            return
        ac, percent = self.power()
        low = not ac and percent is not None and percent <= 20
        if low and not self.low_battery:
            self.say("so... low...", 4000)
        if ac and self.on_ac is False:
            self.charged = True
        self.on_ac, self.low_battery = ac, low

    @property
    def music(self):
        return self.ear.playing

    @music.setter
    def music(self, playing):
        self.ear.playing = playing

    def hear(self, peak):
        """One half second's sound level; works out whether something's playing."""
        self.ear.half_second(peak)

    def listen(self, ms):
        """A look at the sound while he moves to it, `ms` after the last: is
        this a beat?"""
        level = self.level() if self.music else None
        if level is not None:
            self.ear.feed(level, ms / 1000)
        return self.ear.beat(level, ms / 1000)

    def studying(self):
        """Sit quietly beside you rather than dance?"""
        style = self.pet.prefs["music_style"]
        return bool(self.focus) or style == "study" or (
            style == "auto" and not self.desktop_clear()
        )

    def disco_due(self):
        long_enough = self.music_for >= mu.SHOWTIME or self.songs_heard >= mu.SONGS
        return long_enough and self.pet.now - self.last_disco >= mu.DISCO_GAP * 1000

    def music_scene(self):
        """What he does about what's playing, just now."""
        if self.focus:
            return "study"
        if self.ear.drowsy():
            return "lullaby"
        if self.studying():
            return "study"
        if self.shown() and self.disco_due():
            return "disco"
        pick = random.choices(("groove", "band"), (3, 1))[0]
        if pick == self.last_music == "band":
            pick = "groove"
        self.last_music = pick
        return pick

    def hear_song(self):
        """Ask the song's name now and then, and say it when it changes."""
        if self.media is None or not (self.pet.prefs["songs"] and self.pet.prefs["music"]):
            self.song = None
            return
        if not self.music:
            self.song = None
            return
        self.media.poll()
        playing = self.media.latest
        line = mu.title_line(*playing) if playing else None
        if line and line != self.song:
            self.song = line
            self.songs_heard += 1
            if not self.pet.prefs["quiet"]:
                self.say(line, 5000)

    # ── The disco ─────────────────────────────────────────────────

    def disco(self, ms):
        """A mirror ball comes down and coloured lights cross the floor."""
        s, a = self.scale(), self.home()
        self.disco_left, self.disco_t = ms, 0.0
        self.last_disco, self.music_for, self.songs_heard = self.pet.now, 0, 0
        ball = self.thing("disco", through=True)
        ball.draw(self.art.disco[0], s)
        ball.move(int(a.left() + a.width() / 2 - ball.width() / 2), a.top() - ball.height())
        for i in range(len(self.art.lights)):
            self.thing(f"light{i}", through=True).draw(self.art.lights[i], s)
        self._move_disco(0)
        self.sync()
        self.moving()

    def _move_disco(self, dt):
        before = int(self.disco_t / 100)
        self.disco_t += dt
        self.disco_left -= dt
        if self.disco_left <= 0:
            self.end_disco()
            return
        if dt and int(self.disco_t / 100) == before:
            return  # ten steps a second is plenty
        a, s, t = self.home(), self.scale(), self.disco_t
        ball = self.things.get("disco")
        if ball is None:
            return
        ball.draw(self.art.disco[int(t / 200) % 2], s)
        down = min(1.0, t / 1500)  # lowered in on its cord
        ball.move(ball.x(), int(a.top() - ball.height() * (1 - down)))
        count = len(self.art.lights)
        for i in range(count):
            light = self.things[f"light{i}"]
            light.draw(self.art.lights[(i + int(t / 480)) % count], s)
            x = a.left() + a.width() * (i + 0.5) / count - light.width() / 2
            x += math.sin(t / 700 + i * 1.7) * a.width() * 0.08
            light.move(int(x), self.floor() - light.height())

    def end_disco(self):
        self.disco_left = 0.0
        for name in [n for n in self.things if n == "disco" or n.startswith("light")]:
            self.drop_thing(name)

    # ── The garden concert ────────────────────────────────────────

    def concert(self):
        """With music playing and the desktop in view, the flowers sway to it."""
        on = (
            self.music
            and self.pet.prefs["music"]
            and self.pet.prefs["garden"]
            and self.shown()
        )
        sway = (-1 if self.sway > 0 else 1) if on else 0
        if sway != self.sway:
            self.sway = sway
            if "planter" in self.things:
                self.draw_planter()
        if on and self.visitor is None and self.pet.prefs["visitors"]:
            if random.random() < 0.04:
                self.visit("butterfly")

    # ── Focus sessions ────────────────────────────────────────────

    def start_focus(self, minutes):
        """He studies beside you for that long; finishing it grows a flower."""
        self.ready()
        ms = minutes * 60_000
        self.focus = {"left": ms, "total": ms, "at": self.clock(), "half": False}
        pet = self.pet
        if pet.claude_mode() is None and not pet.airborne and not pet.dragging:
            pet.start("study")
        self.say(f"let's focus! {minutes} min", 3500)

    def stop_focus(self):
        if self.focus:
            self.focus = None
            self.say("break time", 2500)
            if self.pet.action == "study":
                self.pet.start("idle")

    def focus_left(self):
        """Whole minutes to go, or None."""
        return None if not self.focus else math.ceil(self.focus["left"] / 60_000)

    def count_focus(self):
        f = self.focus
        now = self.clock()
        gap, f["at"] = now - f["at"], now
        if 0 <= gap < 120:  # time the laptop slept through doesn't count
            f["left"] -= gap * 1000
        if f["left"] <= 0:
            self.finish_focus()
        elif not f["half"] and f["left"] <= f["total"] / 2:
            f["half"] = True
            self.say("halfway!", 2500)

    def finish_focus(self):
        self.focus = None
        colour, grew = self.garden.reward()
        self.mood.proud(self.pet.now)
        self.save()
        if "planter" in self.things:
            self.draw_planter()
        pet = self.pet
        if pet.action in ("study", "idle") and not pet.airborne:
            pet.start("jump_happy", manual=True)
        self.say(
            f"done! a {colour} flower bloomed" if grew else f"done! +1 {colour} flower",
            8000,
        )

    def told_level(self, ms):
        """Where the level can't be read but the players say whether they're
        playing (Linux, over MPRIS): music at a middling level, or none. They're
        asked every ASK_PLAYERS ms; None where there's nobody to ask."""
        if self.media is None or not hasattr(self.media, "playing"):
            return None
        self._ask_in -= ms
        if self._ask_in <= 0:
            self._ask_in = ASK_PLAYERS
            self.media.poll()
        return TOLD_LEVEL if self.media.playing else 0.0

    def level(self):
        """How loud it is this instant, or None if that can't be told."""
        if self.meter is None:
            return None
        try:
            return self.meter()
        except OSError:
            return None

    # ── The clock ─────────────────────────────────────────────────

    def free(self):
        pet = self.pet
        return (
            pet.action in FREE
            and not pet.manual
            and not pet.airborne
            and not pet.dragging
            and not pet.reminding
            and not pet.prefs["quiet"]
            and pet.claude_mode() is None
            and pet.window_under_is_floor()
        )

    def tick(self, dt):
        """Called as he moves on in time."""
        if self.bubble is not None and self.bubble.isVisible():
            self.bubble.left -= dt
            if self.bubble.left <= 0 or not self.pet.isVisible() or self.pet.offscreen:
                self.bubble.hide()
            else:
                self._place_bubble()
        if not self.live:
            return
        for key in self._due:
            if key != "song":
                self._due[key] -= dt
        if self._due["sound"] <= 0:
            self._due["sound"] = 500
            level = self.level() if self.pet.prefs["music"] else None
            if level is None and self.pet.prefs["music"]:
                level = self.told_level(500)
            self.hear(level or 0.0)
            if self.pet.action not in ("groove", "study", "band", "disco"):
                self.ear.feed(level or 0.0, 0.5)  # (those listen for themselves)
        if self._due["sway"] <= 0:
            self._due["sway"] = 450
            self.concert()
        if self._due["second"] <= 0:
            self._due["second"] = 1000
            self.second()
        if self._due["power"] <= 0:
            self._due["power"] = 30_000
            self.check_power()
        if self._due["save"] <= 0:
            self._due["save"] = 60_000
            self.save()

    def _tidy(self):
        """Toys nobody's touched for a while are put away."""
        for name, keep in (("ball", 90), ("cookie", 300)):
            toy, thing = getattr(self, name), self.things.get(name)
            busy = self.pet.action in ("ball", "snack") or (thing and thing.held)
            still = toy is not None and not self.mover.isActive()
            self.idle_toys[name] = self.idle_toys[name] + 1 if still and not busy else 0
            if self.idle_toys[name] >= keep:
                setattr(self, name, None)
                self.drop_thing(name)

    def second(self):
        pet, now = self.pet, self.pet.now
        if pet.prefs["garden"]:
            self.garden.tick(self.clock())
        self._tidy()
        self.sync()
        if self.focus:
            self.count_focus()
        if self.music and pet.prefs["music"]:
            self.music_for += 1
        elif not self.music:
            self.music_for = self.songs_heard = 0
        self._due["song"] -= 1
        if self._due["song"] <= 0:
            self._due["song"] = 4  # (counted in these one-second steps)
            self.hear_song()
        if self.worn and now > self.worn_until:
            self.worn = None
        if pet.action in ("sleep", "snooze"):
            self.mood.napped(now)
        mood = self.current_mood()
        if pet.prefs["moods"] and mood in SAYS and not pet.prefs["quiet"] and not self.focus:
            last, when = self._said
            calm = pet.claude_mode() is None and pet.action not in ("sleep", "snooze")
            if calm and (last != mood or now - when >= SAY_AGAIN):
                self._said = (mood, now)
                self.say(SAYS[mood])
        elif mood not in SAYS:
            self._said = (None, self._said[1])
        self._happenings()

    def _happenings(self):
        """Things that come along by themselves."""
        pet = self.pet
        if pet.prefs["quiet"]:
            return
        garden = pet.prefs["garden"] and self.shown()
        if garden and pet.prefs["visitors"]:
            if self.visitor is None and random.random() < 1 / 90:
                self.visit()
            if not self.rain_left and random.random() < 1 / 1500:
                self.rain()
                if self.free():
                    pet.start("rain")
        if not self.free():
            return
        if self.charged:
            self.charged = False
            pet.start("charged")
        elif pet.action not in MUSIC_SCENES and (
            self.focus or (self.music and pet.prefs["music"])
        ):
            pet.start(self.music_scene())

    def adjust(self, weights):
        """How the things around him change what he picks to do next."""
        if self.sulk:
            self.sulk = False
            if self.pet.prefs["moods"]:
                return {"pout": 1}
        if self.focus or (self.music and self.pet.prefs["music"]):
            return {self.music_scene(): 1}
        weights = dict(weights)
        clear = self.shown()
        if clear and self.pet.prefs["garden"]:
            weights["garden"] = 22 if self.garden.needs_care() else 5
            if self.visitor and self.visitor["kind"] != "snail":
                weights["chase"] = 18
        if not self.desktop_clear():
            weights["confused"] = 9
        if (  # a flower for you, whether or not you're busy
            self.pet.prefs["garden"]
            and self.pet.now - self.last_gift >= GIFT_GAP
            and self.garden.blooms()
        ):
            weights["gift"] = 5
        weights["fishing"] = 4
        if clear:
            weights["ball"] = 2
        if self.pet.prefs["moods"]:
            weights = md.lean(weights, self.current_mood())
        if self.low_battery:
            weights["sleep"] = 2 * weights.get("sleep", 3)
            weights["yawn"] = weights.get("yawn", 0) + 12
        for name in ("garden", "ball", "chase", "snack", "rain"):
            if not clear:
                weights.pop(name, None)
        return weights

    # ── Being told about him ──────────────────────────────────────

    def interrupted(self, action):
        """He's about to do something else: put down what he was holding."""
        if self.holding:
            colour, self.holding = self.holding, None
            self.leave_flower(colour)
        if self.pet.action in MUSIC_SCENES:
            self.headphones, self.pet.lift = False, 0
        if self.pet.action == "disco":
            self.end_disco()
        self.peeking = False

    def clicked(self):
        """A click on him that means something here: True if it was used up."""
        if self.pet.action == "gift" and self.holding:
            self.taken = True
            return True
        if self.pet.action == "hideseek" and self.peeking:
            self.found = True
            return True
        self.interacted()
        return False

    def worn_pieces(self):
        """His headphones and the flower in his hair, as (image, rect)."""
        pet = self.pet
        if not (self.headphones or self.worn) or pet.frame[1].startswith(
            ("upside_", "ceil_", "wall_", "wail")
        ):
            return []
        head, width, mirror = pet._head()
        if head is None:
            return []
        cx, top = head
        cx = width - cx if mirror else cx
        s, at = pet.scale, pet._frame_pos(pet.frame)

        def piece(name, x, y):
            img = pet.sp.props[name]
            return img, QRect(
                at.x() + int(x) * s,
                at.y() + int(y) * s,
                img.width() * s,
                img.height() * s,
            )

        out = []
        if self.headphones:
            out.append(piece("fun_phones", cx - 10, top - 3))
        if self.worn:
            out.append(piece(f"fun_worn_{self.worn}", cx + 4, top - 2))
        return out

    # ── Menus ─────────────────────────────────────────────────────

    def menus(self, menu, make):
        """The Toys and Garden menus. `make(title, parent)` makes a submenu that
        stays up."""
        toys = make("Toys", menu)
        menu.addMenu(toys)
        others = [
            n for n in SCENES if n not in TOYS + list(MUSIC_SCENES) + ["garden", "gift"]
        ]
        for k, group in enumerate((TOYS, others)):
            if k:
                toys.addSeparator()
            for key in group:
                toys.addAction(LABELS[key]).triggered.connect(
                    lambda _=False, k=key: self.pet.play(k)
                )
        tunes = make("Music", menu)
        menu.addMenu(tunes)
        for key in MUSIC_SCENES:
            tunes.addAction(LABELS[key]).triggered.connect(
                lambda _=False, k=key: self.pet.play(k)
            )
        focus = menu.addMenu("Focus session")
        for minutes in FOCUS_MINUTES:
            focus.addAction(f"{minutes} minutes").triggered.connect(
                lambda _=False, m=minutes: self.start_focus(m)
            )
        focus.addSeparator()
        stop = focus.addAction("Stop")
        stop.triggered.connect(lambda _=False: self.stop_focus())

        def show_time_left():
            left = self.focus_left()
            stop.setEnabled(left is not None)
            stop.setText("Stop" if left is None else f"Stop ({left} min left)")

        focus.aboutToShow.connect(show_time_left)
        show_time_left()
        bed = make("Garden", menu)
        menu.addMenu(bed)
        for key in ("garden", "gift"):
            bed.addAction(LABELS[key]).triggered.connect(
                lambda _=False, k=key: self.pet.play(k)
            )
        bed.addAction("Water the flowers").triggered.connect(
            lambda _=False: self.water()
        )
        menu.addAction("Flower collection…").triggered.connect(
            lambda _=False: self.open_book()
        )

    def open_book(self):
        self.book = FlowerBook(self)
        self.book.show()
        self.book.raise_()
        self.book.activateWindow()


class PlayScenes:
    """What he does with it all: behaviours, mixed into the pet. Like the rest,
    generators yielding the milliseconds to hold each step."""

    def window_under_is_floor(self):
        return self._window_under() is None

    def _desktop_or_say(self):
        """Some things only happen where you can see the desktop. Asked for one
        with windows in the way, he says so."""
        self.fun.ready()
        if self.fun.desktop_clear():
            return True
        if self.manual:
            self.pose("look_l")
            self.fun.say("show me the desktop!", 3000)
            yield 1400
            self.pose("idle")
        return False

    def _beside(self, left, width):
        """Walk up to something on the floor, stopping at the nearer side of it;
        +1 if it's then to his right, -1 to his left."""
        yield from self._get_down()
        home = self.fun.home()
        if self.screen_geometry() != home:
            yield from self._travel_to(home)
        s, wide = self.scale, self.iw * self.scale
        spots = [
            (x, way)
            for x, way in ((left - wide - 3 * s, 1), (left + width + 3 * s, -1))
            if home.left() <= x <= home.left() + home.width() - wide
        ]
        if not spots:
            return 1
        x, way = min(spots, key=lambda p: abs(p[0] - self.box_span()[0]))
        yield from self._walk_to(x)
        return way

    def _toward(self, x):
        """Look at screen position x."""
        left, right = self.box_span()
        self.pose("look_l" if x < left else "look_r" if x > right else "idle")

    def _hearts(self, n=4):
        for _ in range(n):
            self._emit(
                "heart",
                self.iw / 2 - 2 + random.uniform(-8, 8),
                random.uniform(-5, -2),
                vx=random.uniform(-2, 2),
                vy=-5,
                life=1500,
            )

    def _act_garden(self):
        if not (yield from self._desktop_or_say()):
            return
        fun, g = self.fun, self.fun.garden
        planter = fun.planter()
        way = yield from self._beside(planter.x(), planter.width())
        look = "look_r" if way > 0 else "look_l"
        self.pose(look)
        yield 600
        while g.weeds:  # pull!
            self.show_frame("jump", 1)
            yield 450
            g.weed()
            fun.draw_planter()
            for _ in range(5):
                self._emit(
                    "leaf",
                    (self.iw if way > 0 else 0) + way * 4,
                    11,
                    vx=random.uniform(-8, 8),
                    vy=-random.uniform(6, 14),
                    g=30,
                    life=900,
                )
            self.pose("happy")
            yield 550
        if g.thirsty() or self.manual:
            can = "fun_can" if way > 0 else "fun_can_left"
            x = self.iw - 2 if way > 0 else -8
            yield from self._move_layer(can, (x, 8), (x + 2 * way, 2), 4, 80)
            self.pose(look)
            for _ in range(12):
                self._emit(
                    "drop",
                    x + (11 if way > 0 else -3) + random.uniform(-1, 1),
                    5,
                    vx=way * random.uniform(3, 7),
                    vy=2,
                    g=26,
                    life=750,
                )
                yield 190
            g.water()
            fun.draw_planter()
            yield from self._move_layer(can, self.layers[can], (x, 8), 3, 80)
            del self.layers[can]
        blooms = g.blooms()
        if blooms:  # and a sniff
            self.pose(look)
            yield 500
            self.pose("blink")
            yield 900
            self._hearts(2)
            self.pose("happy")
            yield 700
            if fun.worn is None and (self.manual or random.random() < 0.3):
                fun.wear(g.slots[random.choice(blooms)]["colour"])
                fun.say("how do i look?", 2500)
                yield 1500
        fun.save()
        self.pose("happy")
        yield 700

    def _act_gift(self):
        fun = self.fun
        fun.ready()
        colour = fun.garden.pick()
        if colour is None:
            if not self.manual:
                return
            self.pose("sad")
            fun.say("nothing's blooming yet", 3000)
            yield 2500
            return
        fun.last_gift = self.now
        fun.taken = False
        if fun.desktop_clear():
            planter = fun.planter()
            way = yield from self._beside(planter.x(), planter.width())
            self.pose("look_r" if way > 0 else "look_l")
            yield 400
            self.show_frame("jump", 1)
            yield 400
        else:
            yield from self._get_down()
        if "planter" in fun.things:
            fun.draw_planter()
        fun.holding = colour
        held = f"fun_flower_{colour}"
        self.layers = {held: (self.iw - 4, -6)}
        self.pose("happy")
        yield 500
        geo = self.screen_geometry()
        wide = self.iw * self.scale
        x = self.cursor[0] if self.cursor else geo.center().x()
        x = min(max(x - wide / 2, geo.left()), geo.left() + geo.width() - wide)
        yield from self._walk_to(x)
        fun.say("for you!", 6000)
        waited = 0
        while not fun.taken and waited < 25_000:
            self.layers = {held: (self.iw - 4, -6 - (waited // 600) % 2)}
            self.pose("happy" if (waited // 1800) % 2 == 0 else "idle")
            yield 100
            waited += 100
        if fun.taken:
            fun.take()
            self.layers = {}
            self._hearts(6)
            fun.say("yay!", 2000)
            yield from self._once("jump_happy")
        else:
            if fun.desktop_clear():
                planter = fun.planter()
                yield from self._beside(planter.x(), planter.width())
            fun.holding = None
            self.layers = {}
            fun.leave_flower(colour)
            fun.say("i'll leave it by the garden", 3000)
            self.pose("idle")
            yield 1500

    def _act_confused(self):
        self.fun.ready()
        yield from self._get_down()
        for side in ("look_l", "look_r"):
            self.pose(side)
            yield 650
        self.pose("surprised")
        self._emit("question", self.iw, -8, vy=-1.5, life=1600)
        self.fun.say(random.choice(CONFUSED), 3000)
        yield 1400
        for _ in range(2):
            self.pose("blink")
            yield 150
            self.pose("surprised")
            yield 500
        self.pose("look_l")
        yield 500
        self.pose("idle")
        yield 600

    def _act_ball(self):
        if not (yield from self._desktop_or_say()):
            return
        fun = self.fun
        yield from self._get_down()
        s, wide = self.scale, self.iw * self.scale
        home = fun.home()
        if self.screen_geometry() != home:
            yield from self._travel_to(home)
        if fun.ball is None:
            way = 1 if self.box_span()[0] < home.center().x() else -1
            fun.toss(
                self.box_span()[0] + way * 2 * wide,
                fun.floor() - 55 * s,
                way * random.uniform(5, 20) * s,
            )
        start, kicks = self.now, 0
        while (
            fun.ball is not None
            and kicks < 6
            and self.now - start < 45_000
            and fun.desktop_clear()
        ):
            b, thing = fun.ball, fun.things["ball"]
            mid = sum(self.box_span()) / 2
            dist = b["x"] + thing.width() / 2 - mid
            low = b["y"] + thing.height() > fun.floor() - 14 * s
            if thing.held or not low:
                self._toward(b["x"])
                yield 150
            elif abs(dist) <= wide / 2 + 5 * s:
                self.show_frame("jump", 1)
                yield 150
                way = 1 if mid < home.center().x() else -1
                if random.random() < 0.25:
                    way = -way
                fun.kick(way * random.uniform(35, 90) * s, -random.uniform(60, 110) * s)
                kicks += 1
                self.pose("happy")
                yield 550
            else:
                step = math.copysign(min(abs(dist) - wide / 3, 30 * s), dist)
                before = self.box_span()[0]
                target = min(
                    max(before + step, home.left()), home.left() + home.width() - wide
                )
                if abs(target - before) < s:
                    self._toward(b["x"])
                    yield 200
                else:
                    yield from self._walk_to(target)
        self.pose("happy")
        yield 900

    def _act_snack(self):
        if not (yield from self._desktop_or_say()):
            return
        fun = self.fun
        yield from self._get_down()
        s, wide = self.scale, self.iw * self.scale
        home = fun.home()
        if self.screen_geometry() != home:
            yield from self._travel_to(home)
        if fun.cookie is None:
            way = 1 if self.box_span()[0] < home.center().x() else -1
            fun.drop_cookie(self.box_span()[0] + way * 2 * wide, fun.floor() - 50 * s)
        start = self.now
        while fun.cookie and self.now - start < 15_000:
            thing = fun.things["cookie"]
            if not thing.held and fun.cookie["y"] >= fun.floor() - thing.height() - 1:
                break
            self._toward(fun.cookie["x"])
            yield 100
        if not fun.cookie:
            return
        if fun.full():
            self.pose("blink")
            fun.say("so full...", 3000)
            yield 3000
            return
        way = yield from self._beside(fun.cookie["x"], fun.things["cookie"].width())
        while fun.cookie and fun.desktop_clear():
            self.pose("look_r" if way > 0 else "look_l")
            yield 350
            self.show_frame("jump", 1)
            yield 200
            for _ in range(5):
                self._emit(
                    "crumb",
                    (self.iw if way > 0 else 0) + way * 3,
                    12,
                    vx=random.uniform(-8, 8),
                    vy=-random.uniform(4, 12),
                    g=30,
                    life=700,
                )
            done = fun.bite()
            self.pose("happy")
            yield 500
            if done:
                break
        self._hearts(4)
        fun.say("yum!", 2000)
        yield from self._once("jump_happy")

    def _act_hideseek(self):
        fun = self.fun
        fun.ready()
        yield from self._get_down()
        fun.found = False
        self.pose("happy")
        fun.say("come find me!", 2500)
        yield 2500
        geo = self.screen_geometry()
        wide, s = self.iw * self.scale, self.scale
        right_edge = geo.left() + geo.width()
        room_l, room_r = self._room()
        side = -1 if room_l <= room_r else 1
        self.offscreen = True
        yield from self._walk_to(geo.left() - wide - s if side < 0 else right_edge + s)
        start = self.now
        while not fun.found and self.now - start < 45_000:
            yield random.uniform(2000, 5000)
            side = random.choice((-1, 1))
            self.set_box_left(geo.left() if side < 0 else right_edge - wide)
            frames = len(self.sp.anims["lurk"].frames)
            for i in range(frames):
                fun.peeking = True
                self.show_frame("lurk", i, side > 0)
                hold = self.sp.anims["lurk"].ms[i] + (900 if i == frames // 2 else 0)
                while hold > 0 and not fun.found:
                    yield min(60, hold)
                    hold -= 60
                if fun.found:
                    break
            fun.peeking = False
            if not fun.found:
                self.set_box_left(geo.left() - wide - s if side < 0 else right_edge + s)
        if not fun.found:
            self.set_box_left(geo.left() - wide - s if side < 0 else right_edge + s)
        else:
            self.pose("surprised")
            yield 400
        inward = geo.left() + 40 * s if side < 0 else right_edge - wide - 40 * s
        yield from self._walk_to(inward)
        self.offscreen = False
        if fun.found:
            fun.mood.delighted(self.now)
            fun.say("you found me!", 2500)
            self._hearts(3)
            yield from self._once("jump_happy")
        else:
            fun.say("i win!", 2500)
            yield from self._once("jump_happy")

    def _act_fishing(self):
        fun = self.fun
        fun.ready()
        yield from self._get_down()
        s, wide = self.scale, self.iw * self.scale
        geo = self.screen_geometry()
        yield from self._walk_to(
            geo.left() + geo.width() * random.uniform(0.15, 0.7) - wide / 2
        )
        self.raise_()  # the line hangs down over the taskbar
        self.pose("idle")
        yield 400
        at = (self.iw - 3, -3)
        self.layers = {"fun_rod_0": at}
        bite = random.uniform(6000, 15_000)
        t, k = 0, 0
        while t < bite:
            k += 1
            self.layers = {f"fun_rod_{k % 2}": at}
            self.pose("blink" if k % 7 == 0 else "look_r")
            yield 700
            t += 700
        self.layers = {"fun_rod_2": at}
        self.pose("surprised")
        self._emit("excl", 11, -8, vy=-2, life=800)
        yield 800
        catch = random.choices(("fish", "boot", None, "seed"), (45, 25, 20, 10))[0]
        self.layers = {"fun_rod_0": at}
        words = {"fish": "a fish!", "boot": "a boot...", None: "it got away"}
        if catch == "seed":
            colour = fun.garden.sow_rare()
            words["seed"] = f"a rare {colour} seed!!"
            fun.save()
        if catch:
            name = f"fun_{catch}"
            for step in range(7):
                u = step / 6
                self.layers = {
                    "fun_rod_0": at,
                    name: (self.iw + 8 - 14 * u, 18 - 28 * u),
                }
                yield 70
        fun.say(words[catch], 2500)
        self.pose("happy" if catch in ("fish", "seed") else "sad")
        yield 2600
        self.layers = {}
        self.pose("idle")
        yield 400

    def _act_chase(self):
        if not (yield from self._desktop_or_say()):
            return
        fun = self.fun
        yield from self._get_down()
        if fun.visitor is None or fun.visitor["kind"] == "snail":
            fun.visit("butterfly")
        wide = self.iw * self.scale
        for _ in range(3):
            thing = fun.things.get("visitor")
            if thing is None or not fun.desktop_clear():
                break
            home = fun.home()
            x = min(
                max(thing.x() - wide / 2, home.left()),
                home.left() + home.width() - wide,
            )
            yield from self._walk_to(x)
            yield from self._once("jump")
        fun.shoo()
        self.pose("happy")
        yield 900

    def _act_rain(self):
        if not (yield from self._desktop_or_say()):
            return
        fun = self.fun
        planter = fun.planter()
        if not fun.rain_left:
            fun.rain()
        yield from self._beside(planter.x(), planter.width())
        umbrella = self.sp.props.get("umbrella")
        if umbrella is not None:
            at = (self.iw - 1 - umbrella.width() / 2, -umbrella.height() + 10)
            self.layers = {"umbrella": at}  # its handle in his right hand
        fun.say("rainy day!", 2500)
        k = 0
        while fun.rain_left > 0:
            k += 1
            self.pose(("look_l", "happy", "look_r", "blink")[k % 4])
            yield 700
        self.layers = {}
        self.pose("happy")
        yield 900

    def _keeps_playing(self, start, length):
        """Asked for: a quarter of a minute. On his own: while the music's on and
        it's still the thing to do, up to `length`."""
        if self.manual:
            return self.now - start < 15_000
        fun = self.fun
        return (
            fun.music
            and self.prefs["music"]
            and not fun.studying()
            and not fun.ear.drowsy()
            and self.now - start < length
        )

    def _notes(self, side=None, up=0):
        side = random.choice((-4, self.iw + 1)) if side is None else side
        self._emit(
            random.choice(("note", "note_pink")),
            side,
            up,
            vx=-3 if side < self.iw / 2 else 3,
            vy=-7,
            life=1300,
        )

    def _act_groove(self):
        """Headphones on and moving to it: swaying through the soft parts,
        bobbing along, and leaping about when it gets big."""
        fun = self.fun
        fun.ready()
        yield from self._get_down()
        yield from self._come_back()
        fun.headphones = True
        self.pose("happy")
        yield 500
        start = beat = full = self.now
        length = random.uniform(40_000, 70_000)
        middle, k, energy = self.x, 0, "medium"
        while self._keeps_playing(start, length):
            if fun.listen(50):
                beat, k, energy = self.now, k + 1, fun.ear.energy()
                if energy == "soft":
                    self.lift = 0
                    self.pose(("look_l", "blink", "look_r", "blink")[k % 4])
                    self.x = middle + (self.scale if k % 2 else -self.scale)
                    if k % 4 == 0:
                        self._notes()
                elif energy == "big":
                    self.x = middle
                    self.lift = 4
                    self.pose("surprised" if k % 4 == 0 else "happy")
                    self._notes(-4)
                    self._notes(self.iw + 1)
                else:
                    self.x = middle
                    self.lift = 1
                    self.pose(("look_l", "happy", "look_r", "happy")[k % 4])
                    if k % 2:
                        self._notes()
            elif self.lift and self.now - beat >= 90:
                self.lift = max(0, self.lift - 1)  # coming down
            if energy != "soft" and self.now - full >= (7000 if energy == "big" else 14_000):
                self.lift = 0
                a = self.sp.anims["dance"]
                lo, hi = a.loop
                yield from self._play("dance", range(lo, hi + 1))
                full = self.now
            yield 50
        self.x, self.lift = middle, 0
        fun.headphones = False
        self.pose("happy")
        yield 700

    def _act_study(self):
        """Beside you with his glasses on and a page, nodding along."""
        fun = self.fun
        fun.ready()
        yield from self._get_down()
        yield from self._come_back()
        geo = self.screen_geometry()
        yield from self._walk_to(
            geo.left() + geo.width() * 0.82 - self.iw * self.scale / 2
        )
        self.pose("idle")
        yield from self._reading_props(True)
        base = dict(self.layers)
        start = turned = nodded = self.now
        look_at, beats = self.now, 0

        def keep():
            if self.manual:
                return self.now - start < 20_000
            if fun.focus:
                return True
            return (
                fun.music
                and self.prefs["music"]
                and fun.studying()
                and not fun.ear.drowsy()
            )

        while keep():
            fun.headphones = fun.music
            step = 60 if fun.music else 250
            if fun.music and fun.listen(step):
                beats += 1
                if beats % 2 == 0:  # a small nod
                    nodded, self.lift = self.now, -1
                    self.layers = {n: (x, y + 1) for n, (x, y) in base.items()}
                    if beats % 16 == 0:
                        self._notes()
            elif self.lift and self.now - nodded >= 180:
                self.lift = 0
                self.layers = dict(base)
            if self.now >= look_at:
                self.pose(random.choice(("read", "read", "read_l", "read_r", "blink")))
                look_at = self.now + (150 if self.frame[1] == "blink" else random.uniform(1200, 3200))
            if self.now - turned >= 20_000:  # over the page
                turned, self.lift = self.now, 0
                x, y = base["page"]
                yield from self._move_layer("page", (x, y), (x + 2, y - 3), 3, 60)
                yield from self._move_layer("page", (x + 2, y - 3), (x, y), 3, 60)
            yield step
        self.lift = 0
        self.layers = dict(base)
        fun.headphones = False
        yield from self._reading_props(False)
        self.pose("happy")
        yield 600

    def _act_band(self):
        """Out comes a guitar, a drum kit or a microphone."""
        fun = self.fun
        fun.ready()
        yield from self._get_down()
        yield from self._come_back()
        which = random.choice(("guitar", "drums", "mic"))
        if which == "guitar":
            kit = {"fun_guitar": (6, 3)}
        elif which == "drums":
            kit = {
                "fun_drums": (-3, 6),
                "fun_stick": (-5, 1),
                "fun_stick_r": (self.iw, 1),
            }
        else:
            kit = {"fun_mic": (self.iw - 1, 3)}
        self.layers = dict(kit)
        self.pose("happy")
        fun.say({"guitar": "rock on!", "drums": "ba-dum tss", "mic": "la la la~"}[which], 2500)
        yield 600
        start, k = self.now, 0
        length = random.uniform(15_000, 25_000)
        while self._keeps_playing(start, length):
            if fun.listen(60):
                k += 1
                self.layers = dict(kit)
                if which == "guitar":
                    self.layers["fun_guitar"] = (6 + k % 2, 3 + k % 2)  # strumming
                    self.pose(("happy", "look_r", "happy", "blink")[k % 4])
                    if k % 2:
                        self._notes(self.iw + 3)
                elif which == "drums":
                    hit = "fun_stick" if k % 2 else "fun_stick_r"
                    x, y = kit[hit]
                    self.layers[hit] = (x + (3 if k % 2 else -3), y + 4)
                    self.pose(("happy", "blink", "happy", "surprised")[k % 4])
                    if k % 3 == 0:
                        self._notes()
                else:
                    self.pose(("happy", "surprised", "blink", "surprised")[k % 4])
                    self._notes(self.iw + 4, -2)
                    if k % 12 == 0:
                        fun.say("la la la~", 1800)
            yield 60
        self.layers = {}
        self.pose("happy")
        fun.say("thank you!", 1800)
        yield 900

    def _act_disco(self):
        if not (yield from self._desktop_or_say()):
            return
        fun = self.fun
        yield from self._get_down()
        home = fun.home()
        if self.screen_geometry() != home:
            yield from self._travel_to(home)
        yield from self._walk_to(home.center().x() - self.iw * self.scale / 2)
        fun.disco(30_000 if self.manual else 60_000)
        self.pose("surprised")
        fun.say("disco!!", 2500)
        yield 1500
        beat = full = self.now
        k = 0
        while (
            fun.disco_left > 0
            and fun.desktop_clear()
            and (self.manual or (fun.music and self.prefs["music"]))
        ):
            if fun.listen(50):
                beat, k = self.now, k + 1
                self.lift = 4 if fun.ear.energy() == "big" else 2
                self.pose(("look_l", "happy", "look_r", "surprised")[k % 4])
                self._notes()
                if k % 4 == 0:
                    self._emit("spark", random.uniform(-6, self.iw + 4), -6, vy=-4, life=700)
            elif self.lift and self.now - beat >= 90:
                self.lift = max(0, self.lift - 1)
            if self.now - full >= 6000:
                self.lift = 0
                a = self.sp.anims["dance"]
                lo, hi = a.loop
                yield from self._play("dance", range(lo, hi + 1))
                full = self.now
            yield 50
        self.lift = 0
        fun.end_disco()
        self.pose("happy")
        yield 900

    def _act_lullaby(self):
        """Long quiet music: off to sleep with his headphones on. Something
        loud, or the music stopping, wakes him."""
        fun = self.fun
        fun.ready()
        yield from self._get_down()
        fun.headphones = True
        yield from self._to_bed()
        self.pose("blink")
        fun.say("zz... ♪", 3000)
        start, n, lively = self.now, 0, 0
        while (
            self.now - start < 15_000
            if self.manual
            else fun.music
            and self.prefs["music"]
            and fun.ear.energy() != "big"
            and lively < 15
        ):
            n += 1
            lively = 0 if fun.ear.energy() == "soft" else lively + 1
            if self.bed:
                self.bed = "bed_quilt_up" if n % 2 else "bed_quilt"
            x, y = self._z_spot()
            kind = "z_small" if n % 3 else "note"
            self._emit(kind, x + 2, y - self.lift, vx=0.7, vy=-2.0, life=3000)
            yield 1300
        woken = fun.ear.energy() == "big"
        fun.ear.soft_for = 0.0
        if woken:
            self.pose("surprised")
            self._emit("excl", 11, -8, vy=-2, life=800)
            yield 700
        yield from self._out_of_bed()
        fun.headphones = False
        self.pose("idle")
        yield 500

    def _act_sigh(self):
        self.fun.ready()
        self.pose("sad")
        yield 1800
        self.pose("blink")
        yield 900
        self.pose("sad")
        self.fun.say("*sigh*", 1800)
        yield 2200
        self.pose("look_l")
        yield 800
        self.pose("look_r")
        yield 800
        self.pose("idle")

    def _act_pebble(self):
        self.fun.ready()
        yield from self._get_down()
        way = 1 if self._room()[1] > self._room()[0] else -1
        yield from self._walk_to(self.box_span()[0] + way * 14 * self.scale)
        self.pose("look_r" if way > 0 else "look_l")
        yield 500
        self.show_frame("jump", 1)
        yield 200
        self._emit(
            "pebble",
            self.iw if way > 0 else -3,
            self.ih - 2,
            vx=way * 18,
            vy=-13,
            g=28,
            life=1100,
        )
        self.pose("look_r" if way > 0 else "look_l")
        yield 1500
        self.pose("idle")
        yield 500

    def _act_pout(self):
        """His back turned. Petting him makes it up."""
        self.fun.ready()
        yield from self._get_down()
        self.pose("back")
        self.fun.say("hmph!", 2500)
        t = 0
        stay = 12_000
        while t < stay:
            self.pose("back")
            yield 3200
            t += 3200
            self.pose("look_l")  # checking whether you've noticed
            yield 500
            t += 500
        self.pose("back")
        yield 600
        self.pose("idle")

    def _act_strut(self):
        self.fun.ready()
        yield from self._get_down()
        s = self.scale
        for way in (1, -1):
            room = self._room()[1 if way > 0 else 0]
            if room > 10 * s:
                self._emit("spark", self.iw / 2, -5, vy=-4, life=700)
                yield from self._walk_to(self.box_span()[0] + way * min(room, 35 * s))
                self.pose("happy")
                for x in (-3, 11, self.iw + 2):
                    self._emit("spark", x, -3, vy=-5, life=700)
                yield 700
        self.fun.say("nailed it", 2200)
        yield from self._once("jump_happy")

    def _act_charged(self):
        self.fun.ready()
        yield from self._get_down()
        self.pose("surprised")
        yield 400
        self.fun.say("ahh, power!", 2500)
        for _ in range(10):
            self._emit(
                "spark",
                random.uniform(-4, self.iw + 2),
                random.uniform(-4, 10),
                vy=-6,
                life=800,
            )
            yield 80
        yield from self._once("jump_happy")
