"""
test_app.py: tests for the work <-> break state transitions.

Run with:  python3 -m unittest -v
No menu bar needed: rumps is replaced with a tiny fake, and sounds and
notifications are captured instead of played.
"""

import sys
import types
import unittest
from unittest import mock

# Fake just enough of rumps for KaijuPomodoro to build without a menu bar.
fake_rumps = types.ModuleType("rumps")


class _App:
    def __init__(self, *args, **kwargs):
        pass


class _MenuItem:
    def __init__(self, title, callback=None):
        self.title = title


class _Timer:
    def __init__(self, *args):
        pass

    def start(self):
        pass


fake_rumps.App, fake_rumps.MenuItem, fake_rumps.Timer = _App, _MenuItem, _Timer
sys.modules.setdefault("rumps", fake_rumps)

import app  # noqa: E402


class TransitionTests(unittest.TestCase):
    def setUp(self):
        self.sounds = []
        patches = [
            mock.patch.object(app, "ensure_assets"),
            mock.patch.object(app, "play", side_effect=self.sounds.append),
            mock.patch.object(app, "notify"),
            mock.patch.object(app, "AUTO_START_NEXT", True),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.pomo = app.KaijuPomodoro()
        self.pomo.running = True

    def finish_session(self):
        """Tick down to zero, as the real one-second timer would."""
        self.pomo.remaining = 1
        self.pomo.tick(None)

    def test_finished_work_switches_to_break(self):
        self.finish_session()
        self.assertEqual(self.pomo.mode, "break")
        self.assertEqual(self.pomo.remaining, app.BREAK_MINUTES * 60)
        self.assertTrue(self.pomo.running)
        self.assertEqual(self.pomo.cities_stomped, 1)
        self.assertEqual(self.sounds, [app.SOUND_JINGLE])

    def test_finished_break_switches_back_to_work(self):
        # Regression: a misspelled sound name crashed here and left Goji in break.
        self.pomo.mode = "break"
        self.finish_session()
        self.assertEqual(self.pomo.mode, "work")
        self.assertEqual(self.pomo.remaining, app.WORK_MINUTES * 60)
        self.assertTrue(self.pomo.running)
        self.assertEqual(self.sounds, [app.SOUND_ROAR])

    def test_full_cycle_keeps_alternating(self):
        for expected in ["break", "work", "break", "work"]:
            self.finish_session()
            self.assertEqual(self.pomo.mode, expected)
        self.assertEqual(self.pomo.cities_stomped, 2)

    def test_skip_switches_without_counting_or_sound(self):
        self.pomo.skip(None)
        self.assertEqual(self.pomo.mode, "break")
        self.assertFalse(self.pomo.running)
        self.assertEqual(self.pomo.cities_stomped, 0)
        self.assertEqual(self.sounds, [])

        self.pomo.skip(None)
        self.assertEqual(self.pomo.mode, "work")


if __name__ == "__main__":
    unittest.main()
