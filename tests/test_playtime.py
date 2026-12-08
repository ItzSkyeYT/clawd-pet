"""Tests for the flower bed, toys, visitors, moods, music and battery."""

import random
import unittest

from test_pet import cp, run_ms, window

import garden as gd
import moods as md
import music as mu
import playtime as pt
import win_media

DAY = 24 * 60 * 60


def app_window(pet):
    """A window in the middle of his screen, as the desktop reports one."""
    a = pet.fun.home()
    return [a.left() + 100, a.top() + 300, 300, 200, 1, 0, 1, "", "w"]


class FlowerBed(unittest.TestCase):
    def setUp(self):
        self.g = gd.Garden(0, random.Random(3))
        self.g.rng.random = lambda: 1.0  # no weeds unless a test wants them

    def only(self, stage):
        for slot in self.g.slots:
            slot.update(growth=stage * gd.GROW / 3, water=1.0)

    def test_a_watered_seed_blooms(self):
        self.only(0)
        self.g.tick(gd.GROW / 2)
        self.assertIn(self.g.stage(0), (1, 2))
        self.g.water()
        self.g.tick(gd.GROW + 60)
        self.assertEqual(self.g.stage(0), 3)

    def test_a_thirsty_flower_droops_and_waits_but_never_dies(self):
        self.only(0)
        self.g.tick(30 * DAY)
        self.assertTrue(all(self.g.droops(i) for i in range(gd.SLOTS)))
        grown = [s["growth"] for s in self.g.slots]
        self.g.tick(31 * DAY)
        self.assertEqual([s["growth"] for s in self.g.slots], grown)
        self.assertEqual(len(self.g.slots), gd.SLOTS)
        self.g.water()
        self.assertFalse(self.g.droops(0))

    def test_weeds_come_up_and_are_pulled(self):
        self.g.rng.random = lambda: 0.0
        self.g.tick(600)
        self.assertEqual(len(self.g.weeds), gd.MAX_WEEDS)
        self.assertTrue(self.g.needs_care())
        while self.g.weed() is not None:
            pass
        self.assertEqual(self.g.weeds, [])

    def test_picking_a_bloom_plants_a_new_seed(self):
        self.only(3)
        self.assertIn(self.g.pick(), gd.COLOURS)
        self.assertEqual(len(self.g.blooms()), gd.SLOTS - 1)
        self.only(1)
        self.assertIsNone(self.g.pick())

    def test_a_lucky_seed_is_a_rare_one(self):
        self.assertIn(self.g.sow_rare(), gd.RARE)

    def test_it_is_saved_and_brought_back(self):
        self.g.collect("gold")
        self.g.weeds = [2]
        back = gd.Garden.restore(self.g.state(), 0)
        self.assertEqual((back.collection, back.weeds), ({"gold": 1}, [2]))
        for junk in (None, {}, {"slots": 3}, {"at": "x", "slots": [], "weeds": []}):
            self.assertEqual(len(gd.Garden.restore(junk, 5).slots), gd.SLOTS)


class Moods(unittest.TestCase):
    def test_left_alone_he_gets_bored(self):
        m = md.Mood(0)
        self.assertEqual(m.current(md.MINUTE), "content")
        self.assertEqual(m.current(md.BORED_AFTER + 1), "bored")
        m.played_with(md.BORED_AFTER + 1)
        self.assertEqual(m.current(md.BORED_AFTER + 2), "playful")

    def test_thrown_about_he_is_grumpy_until_petted(self):
        m = md.Mood(0)
        for t in (1000, 2000, 3000):
            m.thrown(t)
        self.assertEqual(m.current(4000), "grumpy")
        self.assertFalse(m.petted(4000, 100))
        self.assertTrue(m.petted(5000, md.FORGIVE_PETTING))
        self.assertEqual(m.current(5001), "happy")

    def test_throws_far_apart_do_not_count(self):
        m = md.Mood(0)
        for k in range(5):
            m.thrown(k * md.THROW_WINDOW)
        self.assertNotEqual(m.current(5 * md.THROW_WINDOW), "grumpy")

    def test_night_and_long_days_make_him_sleepy(self):
        m = md.Mood(0)
        self.assertEqual(m.current(1000, night=True), "sleepy")
        self.assertEqual(m.current(md.TIRED_AFTER + 1), "sleepy")

    def test_a_mood_tilts_what_he_does(self):
        self.assertIn("sigh", md.lean({"walk": 3}, "bored"))
        self.assertGreater(md.lean({"dance": 3}, "happy")["dance"], 3)
        self.assertEqual(md.lean({"walk": 3}, "content"), {"walk": 3})


class Playing(unittest.TestCase):
    def setUp(self):
        random.seed(11)
        self.pet = cp.ClawdPet(cp.load_sprites(), settings=None)
        self.pet.prefs["visitors"] = False  # nothing comes along unasked
        self.pet.prefs["day_cycle"] = False
        self.pet.show()
        self.fun = self.pet.fun
        self.fun.start()
        self.pet.start("idle")

    def tearDown(self):
        self.pet.timer.stop()
        self.fun.close()
        for name in list(self.fun.things):
            self.fun.drop_thing(name)
        self.pet.hide()
        self.pet.deleteLater()

    def run_scene(self, name, ms=90_000):
        """Play it to its end, moving the loose things along too."""
        self.pet.play(name)
        for _ in range(ms // 16):
            self.pet.advance(16)
            self.fun.animate(16)
            if self.pet.action != name:
                return
        self.fail(f"{name} never finished")

    def until(self, test, ms=60_000):
        for _ in range(ms // 16):
            if test():
                return True
            self.pet.advance(16)
            self.fun.animate(16)
        return False

    def settled(self):
        self.assertEqual(
            (self.pet.layers, self.pet.lift, self.pet.offscreen), ({}, 0, False)
        )
        self.assertTrue(
            self.until(lambda: abs(self.pet._feet() - self.pet._support()[0]) < 2, 5000)
        )

    def test_every_new_scene_plays_through(self):
        for name in pt.SCENES:
            with self.subTest(name):
                self.fun.garden.slots[0]["growth"] = gd.GROW
                self.run_scene(name, 150_000)
                self.settled()
                self.assertIn(name, cp.PLAYABLE)
                self.assertIn(name, cp.LABELS)

    def test_the_desktop_things_hide_behind_any_window(self):
        self.assertIn("planter", self.fun.things)
        self.fun.toss(200, 100)
        self.assertTrue(all(t.isVisible() for t in self.fun.things.values()))
        self.pet.windows_changed([app_window(self.pet)])
        self.assertFalse(any(t.isVisible() for t in self.fun.things.values()))
        self.pet.windows_changed([])
        self.assertTrue(all(t.isVisible() for t in self.fun.things.values()))

    def test_the_planter_stands_on_the_floor(self):
        planter = self.fun.things["planter"]
        self.assertEqual(planter.y() + planter.height(), self.fun.floor())

    def test_asked_for_a_desktop_thing_behind_windows_he_says_so(self):
        self.pet.windows_changed([app_window(self.pet)])
        for name in ("garden", "ball", "snack", "chase", "rain"):
            with self.subTest(name):
                self.pet.play(name)
                self.assertTrue(
                    self.until(
                        lambda: (
                            self.fun.bubble is not None
                            and self.fun.bubble.text == "show me the desktop!"
                        ),
                        3000,
                    )
                )
                self.assertTrue(self.until(lambda: self.pet.action != name, 5000))
        self.assertIsNone(self.fun.ball)

    def test_on_his_own_he_only_gardens_where_you_can_see(self):
        base = {"walk": 5}
        clear = self.fun.adjust(base)
        self.assertIn("garden", clear)
        self.assertNotIn("confused", clear)
        self.pet.windows_changed([app_window(self.pet)])
        busy = self.fun.adjust(base)
        self.assertIn("confused", busy)
        self.assertFalse({"garden", "ball", "gift", "chase"} & set(busy))

    def test_every_so_often_he_brings_a_flower_even_while_you_work(self):
        self.pet.windows_changed([app_window(self.pet)])
        self.fun.garden.slots[0]["growth"] = gd.GROW
        self.assertNotIn("gift", self.fun.adjust({"walk": 5}))  # not straight away
        self.pet.now += pt.GIFT_GAP
        self.assertIn("gift", self.fun.adjust({"walk": 5}))

    def test_gardening_pulls_weeds_and_waters(self):
        g = self.fun.garden
        g.weeds = [0, 3]
        for slot in g.slots:
            slot["water"] = 0.1
        self.run_scene("garden")
        self.assertEqual(g.weeds, [])
        self.assertGreater(min(s["water"] for s in g.slots), 0.9)

    def holding_a_flower(self):
        self.fun.garden.slots[0].update(growth=gd.GROW, colour="blue")
        self.pet.play("gift")
        self.assertTrue(
            self.until(
                lambda: (
                    self.fun.bubble is not None and self.fun.bubble.text == "for you!"
                )
            )
        )
        return self.fun.holding

    def test_clicking_him_takes_the_flower(self):
        colour = self.holding_a_flower()
        self.assertIn(f"fun_flower_{colour}", self.pet.layers)
        self.assertTrue(self.fun.clicked())
        self.assertTrue(self.until(lambda: self.pet.action != "gift"))
        self.assertEqual(self.fun.garden.collection, {colour: 1})
        self.assertIsNone(self.fun.waiting_gift)

    def test_an_untaken_flower_waits_by_the_garden(self):
        colour = self.holding_a_flower()
        self.assertTrue(self.until(lambda: self.pet.action != "gift"))
        self.assertEqual(
            (self.fun.waiting_gift, self.fun.garden.collection), (colour, {})
        )
        self.fun.things["gift"].click()
        self.assertEqual(self.fun.garden.collection, {colour: 1})
        self.assertNotIn("gift", self.fun.things)

    def test_a_flower_is_not_lost_when_claude_calls_him_away(self):
        colour = self.holding_a_flower()
        self.pet.start("work")
        self.assertEqual((self.fun.holding, self.fun.waiting_gift), (None, colour))

    def test_finding_him_ends_hide_and_seek(self):
        self.pet.play("hideseek")
        self.assertTrue(self.until(lambda: self.fun.peeking))
        self.assertTrue(self.fun.clicked())
        self.assertTrue(self.until(lambda: self.fun.bubble.text == "you found me!"))
        self.assertTrue(self.until(lambda: self.pet.action != "hideseek"))
        self.settled()

    def test_the_ball_comes_to_rest_on_the_floor(self):
        self.fun.toss(200, 100, 300)
        for _ in range(3000):
            self.fun.animate(33)
            if not self.fun.mover.isActive():
                break
        ball = self.fun.things["ball"]
        self.assertEqual(ball.y() + ball.height(), self.fun.floor())
        self.assertFalse(self.fun.mover.isActive())

    def test_he_eats_the_cookie_and_gets_full(self):
        for _ in range(3):
            self.run_scene("snack")
            self.assertIsNone(self.fun.cookie)
        self.run_scene("snack")
        self.assertIsNotNone(self.fun.cookie)

    def test_the_bed_is_only_for_a_clear_desktop(self):
        self.pet.start("sleep")
        self.assertTrue(self.until(lambda: self.pet.bed == "bed_quilt"))
        self.pet.windows_changed([app_window(self.pet)])
        self.assertEqual((self.pet.bed, self.pet.lift), (None, 0))
        self.pet.start("sleep")
        run_ms(self.pet, 8000)
        self.assertEqual((self.pet.action, self.pet.bed), ("sleep", None))

    def test_a_bored_bubble_goes_away_by_itself(self):
        self.fun.mood.attention = self.pet.now - md.BORED_AFTER - 1
        self.fun.mood.playful_until = -1
        self.fun.second()
        self.assertTrue(self.fun.bubble.isVisible())
        self.assertEqual(self.fun.bubble.text, "i'm bored...")
        run_ms(self.pet, 6000)
        self.assertFalse(self.fun.bubble.isVisible())
        self.fun.second()  # and not again straight away
        self.assertFalse(self.fun.bubble.isVisible())

    def test_moods_can_be_switched_off(self):
        self.pet.prefs["moods"] = False
        self.fun.mood.attention = self.pet.now - md.BORED_AFTER - 1
        self.fun.second()
        self.assertIsNone(self.fun.bubble)

    def test_thrown_he_sulks_and_petting_makes_up(self):
        for _ in range(3):
            self.fun.thrown()
        self.assertEqual(self.pet._pick_action(), "pout")
        self.pet.start("pout")
        run_ms(self.pet, 500)
        self.fun.petted(md.FORGIVE_PETTING)
        self.assertEqual(self.pet.action, "jump_happy")

    def test_headphones_on_while_something_plays(self):
        level = [0.3]
        self.fun.meter = lambda: level[0]
        self.assertTrue(self.until(lambda: self.pet.action in ("groove", "band"), 20_000))
        self.pet.start("groove")
        self.assertTrue(self.until(lambda: self.fun.headphones, 5000))
        self.assertTrue(self.fun.worn_pieces())
        level[0] = 0.0
        self.assertTrue(self.until(lambda: self.pet.action not in pt.MUSIC_SCENES, 20_000))
        self.assertFalse(self.fun.headphones)

    def test_a_ping_is_not_music(self):
        for peak in (0.5, 0.5, 0, 0, 0, 0, 0, 0, 0, 0):
            self.fun.hear(peak)
        self.assertFalse(self.fun.music)

    def test_claude_working_comes_before_the_music(self):
        self.pet.start("groove")
        self.pet.claude_event({"event": "UserPromptSubmit", "session": "a"})
        self.assertEqual((self.pet.action, self.fun.headphones), ("work", False))

    def test_low_battery_slows_him_and_plugging_in_cheers_him(self):
        state = [(False, 12)]
        self.fun.power = lambda: state[0]
        self.fun.check_power()
        self.assertLess(self.fun.pace(), 1)
        state[0] = (True, 13)
        self.fun.check_power()
        self.assertEqual(self.fun.pace(), 1)
        self.assertTrue(self.fun.charged)
        self.fun.second()
        self.assertEqual(self.pet.action, "charged")

    def test_quiet_mode_brings_nothing_along(self):
        self.pet.prefs["quiet"] = True
        self.fun.music = True
        self.fun.second()
        self.assertEqual(self.pet.action, "idle")

    def test_the_menus_and_the_flower_book(self):
        menu = self.pet.fill_menu(cp.QMenu())
        subs = {a.text(): a.menu() for a in menu.actions() if a.menu()}
        self.assertIn("Throw him a ball", [a.text() for a in subs["Toys"].actions()])
        self.assertIn("Water the flowers", [a.text() for a in subs["Garden"].actions()])
        self.assertIn("Flower collection…", [a.text() for a in menu.actions()])
        self.fun.garden.collect("gold")
        book = pt.FlowerBook(self.fun)
        self.assertIn("× 1", book.labels["gold"].text())
        self.assertIn("not yet", book.labels["pink"].text())

    def test_the_settings_have_playtime_switches(self):
        d = cp.SettingsDialog(self.pet)
        for key in ("garden", "visitors", "moods", "music", "battery", "songs"):
            self.assertIn(key, d.checks)
        d.checks["garden"].setChecked(False)
        self.fun.sync()
        self.assertNotIn("planter", self.fun.things)

    def test_visitors_come_and_go(self):
        for kind in ("butterfly", "bee", "snail"):
            self.fun.visit(kind)
            self.assertTrue(self.fun.things["visitor"].isVisible())
            for _ in range(100_000 // 33):
                self.fun.animate(33)
            self.assertIsNone(self.fun.visitor)


class Listening(unittest.TestCase):
    def hearing(self, ear, peak, seconds):
        for _ in range(int(seconds * 2)):
            ear.half_second(peak)
            ear.feed(peak, 0.5)

    def test_soft_medium_and_big(self):
        for peak, energy in ((0.05, "soft"), (0.35, "medium"), (0.8, "big")):
            ear = mu.Ear()
            self.hearing(ear, peak, 10)
            self.assertEqual(ear.energy(), energy, peak)

    def test_a_drop_after_a_loud_stretch_is_soft_and_a_rise_is_big(self):
        ear = mu.Ear()
        self.hearing(ear, 0.5, 30)
        self.hearing(ear, 0.2, 6)
        self.assertEqual(ear.energy(), "soft")
        ear = mu.Ear()
        self.hearing(ear, 0.2, 30)
        self.hearing(ear, 0.5, 4)
        self.assertEqual(ear.energy(), "big")

    def test_only_a_long_quiet_stretch_is_a_lullaby(self):
        ear = mu.Ear()
        self.hearing(ear, 0.05, mu.DOZE_AFTER - 10)
        self.assertFalse(ear.drowsy())
        self.hearing(ear, 0.05, 20)
        self.assertTrue(ear.drowsy())
        self.hearing(ear, 0.0, 5)
        self.assertFalse(ear.drowsy())

    def test_beats(self):
        ear = mu.Ear()
        steady = sum(ear.beat(None, 0.05) for _ in range(200))
        self.assertIn(steady, range(18, 22))  # about two a second
        ear = mu.Ear()
        for _ in range(100):
            ear.beat(0.1, 0.05)
        ear.since_beat = 1.0
        self.assertTrue(ear.beat(0.6, 0.05))
        self.assertFalse(ear.beat(0.9, 0.05))  # too soon

    def test_song_lines(self):
        self.assertEqual(mu.title_line("Song", "Band"), "\u266a Song - Band")
        self.assertEqual(mu.title_line(" Song ", ""), "\u266a Song")
        self.assertIsNone(mu.title_line("", "Band"))
        self.assertLessEqual(len(mu.title_line("x" * 200, "y")), 46)

    def test_asking_the_name_never_fails(self):
        async def song():
            return "Song", "Band"

        async def broken():
            raise RuntimeError("no player")

        for reader, expected in ((song, ("Song", "Band")), (broken, None)):
            asked = win_media.NowPlaying(reader)
            asked.poll()
            asked.thread.join(5)
            self.assertEqual(asked.latest, expected)

    def test_a_finished_session_grows_a_flower(self):
        g = gd.Garden(0, random.Random(3))
        blooms = len(g.blooms())
        self.assertTrue(g.reward()[1])
        self.assertEqual(len(g.blooms()), blooms + 1)
        for slot in g.slots:
            slot["growth"] = gd.GROW
        colour, grew = g.reward()
        self.assertEqual((grew, g.collection), (False, {colour: 1}))
        self.assertEqual(gd.Garden.restore(g.state(), 0).sessions, 2)


class Player:
    latest = None

    def poll(self):
        pass


class MusicTime(unittest.TestCase):
    setUp = Playing.setUp
    tearDown = Playing.tearDown
    run_scene = Playing.run_scene
    until = Playing.until
    settled = Playing.settled

    def listening(self, peak=0.35):
        self.level = [peak]
        self.fun.meter = lambda: self.level[0]
        self.assertTrue(self.until(lambda: self.fun.music, 20_000))

    def test_he_studies_beside_you_when_windows_are_open(self):
        self.pet.windows_changed([app_window(self.pet)])
        self.listening()
        self.assertTrue(self.until(lambda: self.pet.action == "study", 20_000))
        self.assertTrue(self.until(lambda: self.fun.headphones, 20_000))
        self.assertTrue(self.until(lambda: self.pet.lift == -1, 20_000))  # a nod
        self.level[0] = 0.0
        self.assertTrue(self.until(lambda: self.pet.action != "study", 20_000))
        self.assertEqual(
            (self.pet.lift, self.pet.layers, self.fun.headphones), (0, {}, False)
        )

    def test_what_he_does_can_be_chosen(self):
        self.fun.music = True
        self.pet.prefs["music_style"] = "study"
        self.assertEqual(self.fun.music_scene(), "study")
        self.pet.windows_changed([app_window(self.pet)])
        self.pet.prefs["music_style"] = "dance"
        self.assertIn(self.fun.music_scene(), ("groove", "band"))

    def test_soft_parts_sway_and_big_parts_leap(self):
        for peak, highest in ((0.05, 0), (0.8, 4)):
            self.pet.start("idle")
            self.fun.ear = mu.Ear()
            self.listening(peak)
            self.pet.start("groove")
            seen = {0}
            for _ in range(400):
                run_ms(self.pet, 16)
                if self.pet.frame[0] == "pose":
                    seen.add(self.pet.lift)
            self.assertEqual(max(seen), highest, peak)

    def test_a_long_quiet_stretch_puts_him_to_sleep_and_a_loud_part_wakes_him(self):
        self.listening(0.05)
        self.fun.ear.soft_for = mu.DOZE_AFTER
        self.pet.start(self.fun.music_scene())
        self.assertEqual(self.pet.action, "lullaby")
        self.assertTrue(self.until(lambda: self.pet.bed == "bed_quilt_up"))
        self.assertTrue(self.fun.headphones)
        self.level[0] = 0.9
        self.assertTrue(self.until(lambda: self.pet.action != "lullaby", 20_000))
        self.assertEqual((self.pet.bed, self.fun.headphones), (None, False))

    def test_the_disco_comes_after_a_few_songs_and_leaves_with_the_desktop(self):
        self.listening()
        self.assertNotEqual(self.fun.music_scene(), "disco")
        self.fun.songs_heard = mu.SONGS
        self.assertEqual(self.fun.music_scene(), "disco")
        self.pet.start("disco")
        self.assertTrue(self.until(lambda: "disco" in self.fun.things))
        self.assertTrue(self.fun.things["light0"].isVisible())
        self.assertNotEqual(self.fun.music_scene(), "disco")  # not again yet
        self.pet.windows_changed([app_window(self.pet)])
        self.assertFalse(self.fun.things["disco"].isVisible())
        self.assertTrue(self.until(lambda: self.pet.action != "disco"))
        left = [n for n in self.fun.things if n.startswith(("disco", "light"))]
        self.assertEqual(left, [])

    def test_the_disco_is_put_away_when_he_is_called_off(self):
        self.pet.start("disco", manual=True)
        self.assertTrue(self.until(lambda: "disco" in self.fun.things))
        self.pet.start("work")
        self.assertNotIn("disco", self.fun.things)

    def test_the_flowers_sway_only_while_something_plays(self):
        self.listening()
        leans = set()
        for _ in range(200):
            run_ms(self.pet, 16)
            leans.add(self.fun.sway)
        self.assertTrue({-1, 1} <= leans)
        self.level[0] = 0.0
        self.assertTrue(self.until(lambda: not self.fun.music, 20_000))
        run_ms(self.pet, 1000)
        self.assertEqual(self.fun.sway, 0)

    def test_he_says_each_new_song_once(self):
        self.fun.media = Player()
        self.fun.media.latest = ("Song", "Band")
        self.fun.music = True
        self.fun.hear_song()
        self.assertEqual(self.fun.bubble.text, "\u266a Song - Band")
        self.fun.hear_song()
        self.assertEqual(self.fun.songs_heard, 1)
        self.assertTrue(self.pet.status()["song"])
        self.assertNotIn("Band", str(self.pet.status()))
        self.pet.prefs["songs"] = False
        self.fun.hear_song()
        self.assertIsNone(self.fun.song)

    def test_a_focus_session_runs_its_time_and_pays_a_flower(self):
        clock = [1000.0]
        self.fun.clock = lambda: clock[0]
        self.fun.start_focus(10)
        self.assertEqual((self.pet.action, self.fun.focus_left()), ("study", 10))
        self.assertEqual(self.fun.adjust({"walk": 5}), {"study": 1})
        clock[0] += 3600  # the laptop slept: that doesn't count
        self.fun.count_focus()
        self.assertEqual(self.fun.focus_left(), 10)
        blooms = len(self.fun.garden.blooms())
        for _ in range(10 * 60):
            clock[0] += 1
            if self.fun.focus:
                self.fun.count_focus()
        self.assertIsNone(self.fun.focus)
        self.assertEqual(self.fun.garden.sessions, 1)
        self.assertEqual(len(self.fun.garden.blooms()), blooms + 1)
        self.assertIn("done!", self.fun.bubble.text)

    def test_a_focus_session_can_be_stopped_from_the_menu(self):
        self.fun.start_focus(25)
        menu = self.pet.fill_menu(cp.QMenu())
        focus = next(a.menu() for a in menu.actions() if a.text() == "Focus session")
        stop = focus.actions()[-1]
        self.assertEqual(stop.text(), "Stop (25 min left)")
        stop.trigger()
        self.assertEqual((self.fun.focus, self.pet.action), (None, "idle"))
        self.assertEqual(self.fun.garden.sessions, 0)


class HangingOffThePointer(unittest.TestCase):
    def setUp(self):
        self.pet = cp.ClawdPet(cp.load_sprites(), settings=None)
        self.pet._poll_cursor = True  # as on Windows: he has to ask where it is

    def tearDown(self):
        self.pet.timer.stop()
        self.pet.follower.stop()
        self.pet.deleteLater()

    def test_he_asks_at_the_screens_rate_while_on_it_and_only_then(self):
        self.assertFalse(self.pet.follower.isActive())
        self.pet.action = "grab"
        self.pet._chase_pointer()
        self.assertTrue(self.pet.follower.isActive())
        self.assertLessEqual(self.pet.follower.interval(), 33)
        self.pet._dangling = True
        self.pet.show_frame("dangle", 0)
        at = cp.QCursor.pos()
        self.pet.cursor = (at.x() + 50, at.y() + 50, 0)
        self.pet._follow_pointer()
        self.assertEqual(self.pet.cursor[:2], (at.x(), at.y()))
        self.assertEqual((int(self.pet.x), int(self.pet.y)),
                         tuple(int(v) for v in self.pet._pointer_spot()))
        self.pet.start("idle")
        self.pet._follow_pointer()
        self.assertFalse(self.pet.follower.isActive())

    def test_a_reported_pointer_needs_no_asking(self):
        self.pet.pointer_reported(10, 10)
        self.pet._chase_pointer()
        self.assertFalse(self.pet.follower.isActive())


class DesktopBroughtForward(unittest.TestCase):
    def test_windows_behind_the_desktop_do_not_count(self):
        desk = object.__new__(cp.win_desktop.Desktop)
        order = []  # front to back

        class User:
            def EnumWindows(self, collect, _):
                for hwnd in order:
                    collect(hwnd, 0)

        desk.user, desk.enum_proc = User(), lambda f: f
        desk.foreground = lambda: 0
        desk.info = lambda hwnd, _: window(
            hwnd=hwnd, **{"class": "Progman" if hwnd == 9 else "App"}
        )
        desk.is_desktop = lambda hwnd, name: name == "Progman"
        order[:] = [1, 2, 9]
        self.assertEqual(len(desk.windows(own_pid=1)), 2)
        order[:] = [9, 1, 2]  # Win+D
        self.assertEqual(desk.windows(own_pid=1), [])


if __name__ == "__main__":
    unittest.main()


class OnLinux(unittest.TestCase):
    """The battery from the kernel, and music from the players' own word (MPRIS),
    since there's no speaker level to read there."""

    def supplies(self, **kinds):
        import tempfile, os
        root = tempfile.mkdtemp()
        for name, files in kinds.items():
            os.makedirs(os.path.join(root, name))
            for key, value in files.items():
                with open(os.path.join(root, name, key), "w") as f:
                    f.write(value + "\n")
        return root

    def test_the_battery_is_the_computers_own(self):
        import linux_desktop as ld
        root = self.supplies(
            AC0={"type": "Mains", "online": "0"},
            BAT0={"type": "Battery", "capacity": "15", "status": "Discharging"},
            pen={"type": "Battery", "scope": "Device", "capacity": "0", "status": "Unknown"},
            mouse={"type": "Battery", "scope": "Device", "capacity": "75", "status": "Discharging"},
        )
        self.assertEqual(ld.power_status(root), (False, 15))           # not the pen's 0, nor the mouse's 75
        root = self.supplies(AC0={"type": "Mains", "online": "1"}, BAT0={"type": "Battery", "capacity": "97"})
        self.assertEqual(ld.power_status(root), (True, 97))
        root = self.supplies(BAT0={"type": "Battery", "capacity": "50", "status": "Charging"})   # no charger listed
        self.assertEqual(ld.power_status(root), (True, 50))
        self.assertEqual(ld.power_status(self.supplies()), (True, None))   # a desktop: no battery at all
        self.assertEqual(ld.power_status("/nowhere"), (True, None))

    def test_a_songs_name_from_its_metadata(self):
        import linux_desktop as ld
        self.assertEqual(ld.song({"xesam:title": "Clair de lune", "xesam:artist": ["Debussy"]}),
                         ("Clair de lune", "Debussy"))
        self.assertEqual(ld.song({"xesam:title": "Duet", "xesam:artist": ["A", "B"]}), ("Duet", "A, B"))
        self.assertEqual(ld.song({"xesam:title": "Untitled"}), ("Untitled", ""))
        self.assertIsNone(ld.song({"xesam:artist": ["Nobody"]}))
        self.assertIsNone(ld.song(None))

    def test_a_player_saying_its_playing_is_music(self):
        pet = cp.ClawdPet(cp.load_sprites(), settings=None)
        try:
            player = Player()
            player.playing, player.polls = True, 0

            def poll():
                player.polls += 1
            player.poll = poll
            pet.fun.start(media=player)                # no meter: nothing to measure the level with
            self.assertTrue(run_ms(pet, 20_000, until=lambda: pet.fun.music))
            self.assertGreater(player.polls, 0)
            self.assertLess(player.polls, 20_000 / 1000)    # asked now and then, not every tick
            beats = sum(bool(pet.fun.listen(100)) for _ in range(30))   # 3 s with no level to read:
            self.assertIn(beats, range(5, 8))                          # the steady pulse, about twice a second
            player.playing = False
            self.assertTrue(run_ms(pet, 20_000, until=lambda: not pet.fun.music))
        finally:
            pet.fun.close()
            pet.timer.stop()
            pet.deleteLater()


class Snowhush(unittest.TestCase):
    """Issue #2: desktop weather (Snowhush) settles on normal, dialog and utility
    windows, and Qt's tool windows are utility ones: his see-through windows are
    marked as notifications instead, so it falls past them. And he plays in it."""

    def proc(self, running=True, mode=0, mixed=False, mix=(0, 2)):
        import os, tempfile
        root = tempfile.mkdtemp()
        for pid, comm in (("1", "systemd"), ("77", "snowhush" if running else "kwin_wayland")):
            os.makedirs(os.path.join(root, "proc", pid))
            with open(os.path.join(root, "proc", pid, "comm"), "w") as f:
                f.write(comm + "\n")
        os.makedirs(os.path.join(root, "config", "snowhush"))
        with open(os.path.join(root, "config", "snowhush", "settings"), "w") as f:
            f.write(f"intensity=50\nmode={mode}\nmixed={int(mixed)}\nmix0={mix[0]}\nmix1={mix[1]}\n")
        return os.path.join(root, "proc"), os.path.join(root, "config")

    def test_what_snowhush_is_letting_fall(self):
        import linux_desktop as ld
        self.assertEqual(ld.snowhush_weather(*self.proc(mode=0)), {"snow"})
        self.assertEqual(ld.snowhush_weather(*self.proc(mode=1)), {"leaves"})
        self.assertEqual(ld.snowhush_weather(*self.proc(mode=2)), {"rain"})
        self.assertEqual(ld.snowhush_weather(*self.proc(mode=3)), {"blossom"})
        self.assertEqual(ld.snowhush_weather(*self.proc(mixed=True, mix=(0, 3))), {"snow", "blossom"})
        self.assertIsNone(ld.snowhush_weather(*self.proc(running=False)))   # not running: no weather
        proc, config = self.proc()
        import os
        os.remove(os.path.join(config, "snowhush", "settings"))
        self.assertEqual(ld.snowhush_weather(proc, config), {"snow"})   # never set up: its first default

    def test_his_windows_let_it_fall_past(self):
        import linux_desktop as ld
        marked = []
        real = ld.pass_snow
        ld.pass_snow = lambda w: marked.append(type(w).__name__) or True
        try:
            pet = cp.ClawdPet(cp.load_sprites(), settings=None)
            cp.Prop()
            cp.StatusBubble()
            pt.Thing()
            pt.Bubble()
        finally:
            ld.pass_snow = real
        for kind in ("ClawdPet", "Prop", "StatusBubble", "Thing", "Bubble"):
            self.assertIn(kind, marked)
        pet.timer.stop()
        pet.deleteLater()

    def test_marking_needs_x11_and_is_one_xprop_call(self):
        import linux_desktop as ld
        from PyQt6.QtWidgets import QWidget
        calls = []
        real_run, real_platform = ld.subprocess.run, ld.platform_name
        ld.subprocess.run = lambda cmd, **kw: calls.append(cmd)
        try:
            ld.platform_name = lambda: "offscreen"
            self.assertFalse(ld.pass_snow(QWidget()))          # not X11: nothing to mark, nothing run
            self.assertEqual(calls, [])
            ld.platform_name = lambda: "xcb"
            w = QWidget()
            if ld.shutil.which("xprop"):
                self.assertTrue(ld.pass_snow(w))
                self.assertEqual(calls[0][0], "xprop")
                self.assertEqual(calls[0][-2:], ["_NET_WM_WINDOW_TYPE", "_NET_WM_WINDOW_TYPE_NOTIFICATION"])
        finally:
            ld.subprocess.run, ld.platform_name = real_run, real_platform

    def test_his_kwin_script_still_finds_his_drop_target_by_name(self):
        script = cp.kwin_desktop_script()
        self.assertIn('"Clawd drop target"', script)


class PlayingInTheWeather(unittest.TestCase):
    """While Snowhush runs, he catches what falls on his tongue, and shakes it off
    his head when it piles up there."""

    def setUp(self):
        random.seed(4)
        self.pet = cp.ClawdPet(cp.load_sprites(), settings=None)
        self.pet.show()

    def tearDown(self):
        self.pet.timer.stop()
        self.pet.deleteLater()

    def watch(self, action, ms=15_000):
        frames, kinds, layers = [], set(), set()
        self.pet.play(action)
        for _ in range(int(ms / 16)):
            self.pet.advance(16)
            frames.append(self.pet.frame[1])
            kinds |= {q["kind"] for q in self.pet.particles}
            layers |= set(self.pet.layers)
            if self.pet.action != action:
                break
        return frames, kinds, layers

    def test_only_while_it_falls(self):
        self.pet.weather = None
        picks = {self.pet._pick_action() for _ in range(400)}
        self.assertFalse(picks & {"catch_weather", "shake_weather"})
        self.pet.weather = {"snow"}
        self.pet.prefs["activity"] = "lively"
        picks = {self.pet._pick_action() for _ in range(600)}
        self.assertTrue(picks & {"catch_weather", "shake_weather"}, picks)

    def test_he_catches_flakes_on_his_tongue(self):
        self.pet.weather = {"snow"}
        frames, kinds, layers = self.watch("catch_weather")
        self.assertIn("catch", frames)                       # head back, mouth open
        self.assertIn("flake", kinds)
        self.assertNotEqual(self.pet.action, "catch_weather")

    def test_rain_leaves_and_petals_too(self):
        for weather, kind in (({"rain"}, "drop"), ({"leaves"}, "leaf"), ({"blossom"}, "petal")):
            self.pet.weather = weather
            frames, kinds, layers = self.watch("catch_weather")
            self.assertIn(kind, kinds, weather)

    def test_it_piles_on_his_head_and_he_shakes_it_off(self):
        self.pet.weather = {"snow"}
        frames, kinds, layers = self.watch("shake_weather")
        self.assertTrue({"pile_snow_0", "pile_snow_2"} <= layers, layers)   # it builds up...
        self.assertIn("flake", kinds)                                       # ...and flies off
        self.assertEqual(self.pet.layers, {})

    def test_on_top_of_his_hat(self):
        self.pet.weather = {"snow"}
        self.pet.prefs["hat"] = "santa_hat"
        self.pet.settle_hat()
        self.pet.play("shake_weather")
        self.assertTrue(run_ms(self.pet, 6000, until=lambda: "pile_snow_2" in self.pet.layers))
        _, hat = self.pet._hat_image()
        pile = self.pet._prop_rect(self.pet.sp.props["pile_snow_2"], *self.pet.layers["pile_snow_2"])
        self.assertLessEqual(pile.bottom(), hat.top() + 2 * self.pet.scale)    # sitting on the hat's tip

    def test_play_has_them_whatever_the_weather(self):
        self.pet.weather = None
        frames, kinds, layers = self.watch("catch_weather")
        self.assertIn("flake", kinds)                        # snow, when nothing's falling


class OutOfBed(unittest.TestCase):
    """Issue #4: he was carried about the screen asleep in his bed. A drag whose
    button-up never reached him kept moving him with the pointer, whatever he
    did next; and anything that ends his nap leaves the bed behind."""

    def setUp(self):
        random.seed(2)
        self.pet = cp.ClawdPet(cp.load_sprites(), settings=None)
        self.pet.show()
        self.pet.fun.start()
        self.pet.fun.desktop_clear = lambda: True
        self.pet.start("idle")

    def tearDown(self):
        self.pet.fun.close()
        self.pet.timer.stop()
        self.pet.deleteLater()

    def in_bed(self, own=False):
        (self.pet.start if own else self.pet.play)("sleep")      # his own nap, or one from Play
        self.assertTrue(run_ms(self.pet, 15_000, until=lambda: self.pet.bed))
        self.assertTrue(self.pet.bed)

    def on_him(self):
        from PyQt6.QtCore import QPointF
        left, right = self.pet.box_span()
        return QPointF((left + right) / 2, self.pet._feet() - 10)

    def mouse(self, kind, p, held=True):
        """A press, move or release at p (on the screen); `held`: is the left button down."""
        from PyQt6.QtCore import QEvent, QPointF, Qt
        from PyQt6.QtGui import QMouseEvent
        local = QPointF(p.x() - self.pet.x, p.y() - self.pet.y)
        button = Qt.MouseButton.NoButton if kind == QEvent.Type.MouseMove else Qt.MouseButton.LeftButton
        buttons = Qt.MouseButton.LeftButton if held else Qt.MouseButton.NoButton
        e = QMouseEvent(kind, local, p, button, buttons, Qt.KeyboardModifier.NoModifier)
        {QEvent.Type.MouseButtonPress: self.pet.mousePressEvent,
         QEvent.Type.MouseMove: self.pet.mouseMoveEvent,
         QEvent.Type.MouseButtonRelease: self.pet.mouseReleaseEvent}[kind](e)

    def pick_up(self):
        from PyQt6.QtCore import QEvent, QPointF
        at = self.on_him()
        self.mouse(QEvent.Type.MouseButtonPress, at)
        self.mouse(QEvent.Type.MouseMove, at + QPointF(40, -200))
        self.pet.advance(16)
        self.assertEqual(self.pet.action, "held")
        self.assertTrue(self.pet.dragging)
        return at + QPointF(40, -200)

    def test_picked_up_he_leaves_the_bed(self):
        self.in_bed()
        self.pick_up()
        self.assertIsNone(self.pet.bed)
        self.assertEqual(self.pet.lift, 0)

    def test_claude_code_starting_work_leaves_the_bed_too(self):
        self.in_bed(own=True)                     # a nap from Play finishes first, by design
        self.pet.claude_event({"event": "UserPromptSubmit", "session": "s"})
        self.pet.claude_event({"event": "PreToolUse", "session": "s", "tool": "Bash"})
        self.assertTrue(run_ms(self.pet, 3000, until=lambda: self.pet.action == "work"))
        self.assertIsNone(self.pet.bed)
        self.assertEqual(self.pet.lift, 0)

    def test_a_drag_whose_button_up_never_came_ends_at_the_next_move(self):
        from PyQt6.QtCore import QEvent, QPointF
        held_at = self.pick_up()
        where = (self.pet.x, self.pet.y)
        # the button came up somewhere he never heard of it: the next move says so
        self.mouse(QEvent.Type.MouseMove, held_at + QPointF(300, 100), held=False)
        self.assertFalse(self.pet.dragging)
        self.assertIsNone(self.pet._press)
        self.assertEqual((self.pet.x, self.pet.y), where)        # not carried off to the pointer
        self.assertEqual(self.pet.action, "fall")                # put down where you had him
        self.mouse(QEvent.Type.MouseMove, held_at + QPointF(-200, 50), held=False)
        self.assertEqual((self.pet.x, self.pet.y), where)

    def test_a_scene_starting_mid_drag_ends_the_drag_and_he_comes_down_first(self):
        from PyQt6.QtCore import QEvent, QPointF
        held_at = self.pick_up()
        self.pet.start("sleep")                   # whatever starts something else, the drag is over
        self.assertFalse(self.pet.dragging)
        x = self.pet.x
        self.mouse(QEvent.Type.MouseMove, held_at + QPointF(300, 100))
        self.assertEqual(self.pet.x, x)           # moving the pointer about no longer carries him
        self.assertTrue(run_ms(self.pet, 20_000, until=lambda: self.pet.bed))
        self.assertFalse(self.pet.airborne)
        self.assertAlmostEqual(self.pet.y, self.pet.ground_y(), delta=1)   # his bed's on the floor
