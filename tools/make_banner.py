#!/usr/bin/env python3
"""Draws the README's banner and the status bubble GIF from Clawd himself:
the real sprites, the real behaviours and his own paint(), offscreen, like
make_media.py (whose mock desktop and GIF writer this borrows).

    python tools/make_banner.py        # docs/media/banner.gif and status_bubble.gif

Run from the project root. Needs Pillow."""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_media as mm  # noqa: E402  (sets up Qt offscreen first)

from PyQt6.QtCore import Qt  # noqa: E402
from PyQt6.QtGui import QColor, QFont, QImage, QPainter  # noqa: E402

cp = mm.cp
W, H = 860, 300                     # wider and GitHub would shrink it, blurring the pixels
FLOOR = H - 26                      # where they stand: on a taskbar strip
SKY = QColor("#1c1b19")
STAR, STAR_DIM = QColor("#e8e3d8"), QColor("#6b6559")
ORANGE, SHADE = QColor(*cp.BODY), QColor("#8a4630")
TEXT, DIM = QColor("#f5f4ed"), QColor("#a8a29e")
BUBBLE_LINES = (("busy", "clawd-pet", "Read"), ("waiting", "line-tangle", "needs you"), ("done", "docs", "done"))


def pixel_text(text, px, scale, colour, bold=True):
    """Text drawn small without anti-aliasing, then blown up: pixel art letters."""
    f = QFont("Consolas")
    f.setStyleHint(QFont.StyleHint.Monospace)
    f.setPixelSize(px)
    f.setBold(bold)
    f.setStyleStrategy(QFont.StyleStrategy.NoAntialias)
    probe = QImage(1, 1, QImage.Format.Format_ARGB32)
    p = QPainter(probe)
    p.setFont(f)
    r = p.fontMetrics().boundingRect(text)
    p.end()
    img = QImage(r.width() + 2, r.height() + 2, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setFont(f)
    p.setPen(colour)
    p.drawText(1 - r.x(), 1 - r.y(), text)
    p.end()
    return img.scaled(img.width() * scale, img.height() * scale)


class Actor:
    """One Clawd, standing at `slot` (where his box's left edge goes) on the banner's floor."""

    def __init__(self, slot, seed, floor=FLOOR, scale=3):
        random.seed(seed)
        cp.wall_clock = lambda: mm.AFTERNOON
        pet = self.pet = cp.ClawdPet(mm.SPRITES, settings=None)
        pet.prefs["status"] = False                     # the banner draws its own bubble
        pet.show()
        pet.timer.stop()
        pet.launch_claude_code = lambda *a, **k: None
        pet.set_scale(scale)
        pet.set_box_left(900)
        pet.y = pet.ground_y()
        pet.start("idle")
        pet.advance(16)
        left, _ = pet.box_span()
        self.dx, self.dy = slot - left, floor - pet._feet()
        self.slot = slot

    def head(self):
        """Where his box's middle and top are, on the banner."""
        left, right = self.pet.box_span()
        return (left + right) / 2 + self.dx, self.pet.y + self.pet.home_px.y() + self.dy

    def paint(self, p):
        p.save()
        p.translate(int(self.pet.x + self.dx), int(self.pet.y + self.dy))
        self.pet.paint(p)
        p.restore()


def sky(p, w, h, seed=7):
    p.fillRect(0, 0, w, h, SKY)
    rnd = random.Random(seed)
    for _ in range(int(w * h / 2600)):                  # a still, pixel starfield
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.75))
        p.fillRect(x - x % 2, y - y % 2, 2, 2, STAR if rnd.random() < 0.3 else STAR_DIM)
    p.fillRect(0, h - 26, w, 26, mm.PANEL)


def bubble_image(lines, t, scale=4):
    b = cp.StatusBubble()
    b.set_lines(lines, int(t // 110) % 8, scale)
    return b.grab().toImage()


def banner():
    title = pixel_text("Clawd", 16, 6, ORANGE)
    shadow = pixel_text("Clawd", 16, 6, SHADE)
    tag1 = pixel_text("a desktop pet that follows Claude Code", 11, 2, TEXT, bold=False)
    tag2 = pixel_text("Linux + Windows  ·  status bubble", 11, 2, DIM, bold=False)

    wave, work, dance, party = Actor(530, 1), Actor(606, 2), Actor(682, 3), Actor(758, 4)
    wave.pet.play("wave")
    dance.pet.play("dance")
    work.pet.claude_event({"event": "UserPromptSubmit", "session": "s"})
    work.pet.claude_event({"event": "PreToolUse", "session": "s", "tool": "Read"})
    party.pet.claude_event({"event": "UserPromptSubmit", "session": "s"})
    for a in (wave, work, dance, party):
        for _ in range(10):
            a.pet.advance(mm.STEP_MS)
    party.pet.sessions["s"]["since"] -= 10 * 60_000         # a good long job, then done
    party.pet.claude_event({"event": "Stop", "session": "s"})

    frames, t = [], 0
    while t < 4800:
        for _ in range(mm.FRAME_MS // mm.STEP_MS):
            for a in (wave, work, dance, party):
                a.pet.advance(mm.STEP_MS)
            t += mm.STEP_MS
        if dance.pet.action != "dance":
            dance.pet.play("dance")
        if wave.pet.action != "wave":
            wave.pet.play("wave")
        img = QImage(W, H, QImage.Format.Format_RGB32)
        p = QPainter(img)
        sky(p, W, H)
        p.drawImage(44 + 6, 44 + 6, shadow)
        p.drawImage(44, 44, title)
        p.drawImage(48, 44 + title.height() + 22, tag1)
        p.drawImage(48, 44 + title.height() + 22 + tag1.height() + 10, tag2)
        for a in (wave, work, dance, party):
            a.paint(p)
        cx, top = work.head()
        b = bubble_image(BUBBLE_LINES, t)
        p.drawImage(int(cx - b.width() / 2), int(top - 11 * work.pet.scale - b.height()), b)
        p.end()
        frames.append(img)
    mm.write_gif(os.path.join(mm.OUT, "banner.gif"), frames, mm.FRAME_MS)


def status_gif():
    """One Clawd at work while his bubble's sessions come and go."""
    w, h = 400, 280
    me = Actor(w // 2 - 40, 5, floor=h - 26, scale=4)
    pet = me.pet
    script = [(0, "UserPromptSubmit", "a", {"project": "clawd-pet"}),
              (200, "PreToolUse", "a", {"tool": "Read", "project": "clawd-pet"}),
              (900, "UserPromptSubmit", "b", {"project": "line-tangle"}),
              (1400, "PreToolUse", "a", {"tool": "Edit", "project": "clawd-pet"}),
              (2200, "PreToolUse", "b", {"tool": "Grep", "project": "line-tangle"}),
              (3300, "Stop", "b", {}),
              (4300, "PreToolUse", "a", {"tool": "Bash", "project": "clawd-pet"})]
    frames, t, k = [], 0, 0
    while t < 6000:
        while k < len(script) and script[k][0] <= t:
            _, ev, sid, more = script[k]
            pet.claude_event({"event": ev, "session": sid, **more})
            k += 1
        for _ in range(mm.FRAME_MS // mm.STEP_MS):
            pet.advance(mm.STEP_MS)
            t += mm.STEP_MS
        lines = cp.status_lines(pet.sessions, pet.now)   # what his own bubble would list
        img = QImage(w, h, QImage.Format.Format_RGB32)
        p = QPainter(img)
        p.fillRect(0, 0, w, h, mm.WALL)                  # the README's mock desktop, like its other GIFs
        p.fillRect(0, h - 26, w, 26, mm.PANEL)
        me.paint(p)
        if lines:
            cx, top = me.head()
            b = bubble_image(lines, t)
            p.drawImage(int(cx - b.width() / 2), int(top - 11 * pet.scale - b.height()), b)
        p.end()
        frames.append(img)
    mm.write_gif(os.path.join(mm.OUT, "status_bubble.gif"), frames, mm.FRAME_MS)


if __name__ == "__main__":
    banner()
    status_gif()
    print("wrote docs/media/banner.gif and docs/media/status_bubble.gif")
