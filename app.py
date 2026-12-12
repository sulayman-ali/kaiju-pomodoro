"""
app.py: Kaiju Pomodoro, a menu bar timer starring Goji the 8-bit kaiju.

How it works:
rumps gives us a menu bar item. A rumps.Timer calls `tick()` once per second.
If the timer is running, we subtract one second; when it hits zero we play a
sound, show a notification, and flip between "work" and "break" mode.
`refresh()` redraws the countdown text, the icon and the menu labels.
"""

import subprocess

import rumps

from assets import ICON_BREAK, ICON_WORK, SOUND_JINGLE, SOUND_ROAR, ensure_assets

# ---- Settings you can change ------------------------------------------------
WORK_MINUTES = 25
BREAK_MINUTES = 5
AUTO_START_NEXT = True  # start the next session automatically when one ends
# -----------------------------------------------------------------------------

# Hide the Python rocket from the Dock so this lives only in the menu bar.
# This must run before rumps creates the app.
try:
    from AppKit import NSBundle

    NSBundle.mainBundle().infoDictionary()["LSUIElement"] = "1"
except Exception:
    pass

# use monospaced digits so the menu bar never shifts 
try:
    from AppKit import NSAttributedString, NSFont, NSFontAttributeName

    _size = NSFont.menuBarFontOfSize_(0).pointSize()
    CLOCK_FONT = NSFont.monospacedDigitSystemFontOfSize_weight_(_size, 0.0)
except Exception:
    CLOCK_FONT = None

def play(sound_path):
    """Play a sound without freezing the app (afplay ships with macOS)."""
    subprocess.Popen(["afplay", sound_path])


def notify(title, message):
    """Show a macOS notification banner via AppleScript."""
    script = [
        "osascript",
        "-e", "on run argv",
        "-e", "display notification (item 2 of argv) with title (item 1 of argv)",
        "-e", "end run",
        title,
        message,
    ]
    subprocess.Popen(script)


class KaijuPomodoro(rumps.App):
    def __init__(self):
        ensure_assets()
        super().__init__("Kaiju Pomodoro", icon=ICON_WORK, template=False, quit_button="Quit")

        # Timer state
        self.mode = "work"                    # "work" or "break"
        self.remaining = WORK_MINUTES * 60    # seconds left in this session
        self.running = False
        self.cities_stomped = 0               # finished work sessions

        # Menu items (kept as attributes so we can rename them later)
        self.start_item = rumps.MenuItem("Start", callback=self.toggle)
        self.mode_item = rumps.MenuItem("")       # no callback = greyed-out label
        self.counter_item = rumps.MenuItem("")
        self.menu = [
            self.start_item,
            rumps.MenuItem("Skip", callback=self.skip),
            rumps.MenuItem("Reset", callback=self.reset),
            None,  # separator line
            self.mode_item,
            self.counter_item,
        ]

        # Tick every second, forever. tick() ignores ticks while paused.
        self.ticker = rumps.Timer(self.tick, 1)
        self.ticker.start()
        self.refresh()

    # ---- Menu actions --------------------------------------------------------
    def toggle(self, _sender):
        self.running = not self.running
        self.refresh()

    def skip(self, _sender):
        self.next_mode(finished=False)

    def reset(self, _sender):
        self.running = False
        self.mode = "work"
        self.remaining = WORK_MINUTES * 60
        self.refresh()

    # ---- Timer logic ---------------------------------------------------------
    def tick(self, _timer):
        if not self.running:
            self.apply_clock_font()
            return
        self.remaining -= 1
        if self.remaining <= 0:
            self.next_mode(finished=True)
        else:
            self.refresh()

    def next_mode(self, finished):
        """Switch work -> break or break -> work."""
        if self.mode == "work":
            if finished:
                self.cities_stomped += 1
                play(SOUND_JINGLE)
                notify("RAAAWR! City stomped.", f"Take a {BREAK_MINUTES} minute nap, Goji.")
            self.mode = "break"
            self.remaining = BREAK_MINUTES * 60
        else:
            if finished:
                play(SOUND_RAWR)
                notify("Goji is awake!", f"Back to stomping for {WORK_MINUTES} minutes.")
            self.mode = "work"
            self.remaining = WORK_MINUTES * 60

        self.running = AUTO_START_NEXT and finished
        self.refresh()
    
    def apply_clock_font(self):
        """Redraw menu bar w/ monospaced font"""

        nsapp = getattr(self, "_nsapp", None)
        if CLOCK_FONT is None or nsapp is None:
            return 
        
        styled = NSAttributedString.alloc().initWithString_attributes_(
            self.title, {NSFontAttributeName: CLOCK_FONT}
        )
        nsapp.nsstatusitem.button().setAttributedTitle_(styled)

    # ---- Drawing -------------------------------------------------------------
    def refresh(self):
        minutes, seconds = divmod(self.remaining, 60)
        clock = f"{minutes:02d}:{seconds:02d}"
        self.title = clock if self.running else f"{clock} ⏸"
        self.apply_clock_font()
        self.icon = ICON_WORK if self.mode == "work" else ICON_BREAK
        self.start_item.title = "Pause" if self.running else "Start"
        self.mode_item.title = "Mode: Stomping" if self.mode == "work" else "Mode: Breaky"
        self.counter_item.title = f"Cities stomped: {self.cities_stomped}"


if __name__ == "__main__":
    KaijuPomodoro().run()
