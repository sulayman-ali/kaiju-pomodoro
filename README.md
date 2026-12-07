# Kaiju Pomodoro

<p align="center">
  <img src="assets/goji_break_large.jpg" alt="Goji in a party hat, celebrating a break" width="320">
</p>

A tiny macOS menu bar Pomodoro timer starring Goji, an 8-bit kaiju.
25 minutes of stomping, 5 minutes of napping.

## Setup

```bash
cd kaiju-pomodoro
chmod +x run.sh   # only needed once
./run.sh
```

That's it. The first run creates a `.venv` folder and installs `rumps`
(the only dependency). Chomp appears in your menu bar.
If nothing shows up, run `./run.sh --debug` to see errors.

## Using it

Click Goji in the menu bar:

- **Start / Pause**: run or pause the countdown
- **Skip**: jump to the next session
- **Reset**: back to a fresh 25:00 work session
- **Quit**: close the app

When a work session ends you hear a chiptune roar and get a notification.
When a break ends you get a rising jingle.

## Files

| File | What it does |
| --- | --- |
| `app.py` | The menu bar app and timer logic (about 130 lines) |
| `assets.py` | Draws the pixel art from text grids and synthesizes the 8-bit sounds |
| `run.sh` | Sets up the environment and launches the app |
| `assets/` | Generated PNG icons and WAV sounds (created automatically) |

## Customizing

- **Durations**: change `WORK_MINUTES`, `BREAK_MINUTES` at the top of `app.py`.
- **Stop auto-starting**: set `AUTO_START_NEXT = False`.
- **Redraw Goji**: edit `SPRITE_WORK` / `SPRITE_BREAK` in `assets.py` (each
  character is a pixel; colors are in `PALETTE`), then run
  `.venv/bin/python assets.py` and restart the app.

## Launch at login (optional)

System Settings > General > Login Items > click **+** and add `run.sh`
(you may need to set it to open with Terminal).

## Notifications

The first notification may ask for permission for "Script Editor". Allow it
in System Settings > Notifications if banners don't show.
