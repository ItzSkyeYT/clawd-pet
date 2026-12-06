<div align="center">

<img src="docs/media/banner.gif" width="860" alt="Clawd: four Clawds on a taskbar at night, waving, reading, dancing and celebrating, with a status bubble listing Claude Code sessions">

<br>

[![Linux](https://img.shields.io/badge/Linux-X11%20%7C%20Wayland-d87756?style=flat-square&logo=linux&logoColor=white)](#desktops)
[![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-d87756?style=flat-square&logo=windows&logoColor=white)](#windows)
[![Python](https://img.shields.io/badge/Python-3-34322e?style=flat-square&logo=python&logoColor=white)](#install)
[![PyQt6](https://img.shields.io/badge/PyQt6-41cd52?style=flat-square&logo=qt&logoColor=white)](#how-it-works)
[![Claude Code hooks](https://img.shields.io/badge/Claude%20Code-hooks-d87756?style=flat-square&logo=anthropic&logoColor=white)](#claude-code-hooks)
[![Code: MIT](https://img.shields.io/badge/code-MIT-34322e?style=flat-square)](LICENSE)
[![Art: all rights reserved](https://img.shields.io/badge/art-all%20rights%20reserved-34322e?style=flat-square)](LICENSE-ASSETS.md)

# Clawd

**Clawd, the Claude Code mascot, as a desktop pet for Linux and Windows.**

He lives on your taskbar, climbs your windows, follows what Claude Code is doing,<br>
shows you which sessions are working and which are done, and reminds you to drink some water.

<img src="docs/media/wave.gif" width="260" alt="Clawd waving"> <img src="docs/media/work_read.gif" width="260" alt="Clawd reading with his glasses on"> <img src="docs/media/dance.gif" width="260" alt="Clawd dancing">

</div>

Every animation is traced pixel for pixel from Anthropic's official Clawd GIFs, so he
moves the way he does in the Claude apps. The rest (hats, props, the umbrella, the
birthday cake) is drawn on the same pixel grid, in the same palette.

> **This is a fork.** Clawd's desktop pet was made by Mel Boro:
> [ItzSkyeYT/clawd-pet](https://github.com/ItzSkyeYT/clawd-pet), for Linux. This fork adds
> a [Windows version](#windows) and [some extras](#what-this-fork-adds). The Windows work
> is on the `windows` branch.

> Unofficial fan project. Clawd and his artwork belong to Anthropic; this project isn't
> affiliated with or endorsed by Anthropic.

- [Install](#install) · [on Windows](#windows)
- [What he does](#what-he-does): [on his own](#on-his-own) ·
  [with Claude Code](#with-claude-code) · [around your desktop](#around-your-desktop) ·
  [with you](#with-you) · [time and seasons](#time-and-seasons) · [reminders](#reminders)
- [Controls](#controls) · [Settings](#settings) · [Claude Code hooks](#claude-code-hooks)
- [How it works](#how-it-works) · [Development](#development) · [License](#license)

## What this fork adds

Built and tested on Windows 11. I haven't tried these on Linux.

- **Non-stop activity:** he's always up to something, or asleep.
- **A bed** for his naps.
- **Screen antics:** he inspects your taskbar, climbs the side of the screen and hangs upside down from the top.
- **A Play menu that stays open**, so you can try one thing after another.
- **A flower bed** on the desktop. It grows from seed to bloom; he waters and weeds it. Click it to water, drag it to move it. Flowers droop when thirsty and never die.
- **Flower gifts:** now and then he brings you one. Click him to take it; see **Flower collection…** in his menu.
- **Toys:** a ball, cookies, hide and seek, fishing off the taskbar.
- **Visitors and weather:** butterflies, bees, a snail, the odd shower.
- **Moods:** happy, playful, bored, sleepy, grumpy, proud. A small bubble says when he's bored or grumpy.
- **Music:** while anything plays he puts headphones on. With windows open he sits beside you and studies, nodding along; on a clear desktop he dances (choose one or the other under **While music plays**).
  - He sways to soft parts and leaps to big ones, and sometimes brings out a guitar, drums or a microphone.
  - After a few songs (or eight minutes) on a clear desktop, a disco ball and coloured lights come down. The flowers sway and butterflies bob in time.
  - Three minutes of quiet music sends him to sleep. A loud part wakes him.
  - He says the name of each new song, as Windows' media controls report it. It's never saved or sent anywhere.
  - For energy and beats he reads only the speaker level, never the audio, so a player turned well down counts as quiet.
- **Focus session:** pick 10, 25 or 50 minutes from his menu. He studies with you, and finishing makes a flower bloom.
- **Battery:** sluggish when low, cheers when plugged in.

The flower bed, ball, cookie, visitors, rain and his bed only show while no window is on screen. Each of these can be switched off under **Settings → Playtime**.

## Windows

You need 64-bit Windows 10 or 11 and [Python](https://www.python.org/downloads/) 3.10 or
newer (tick **Add python.exe to PATH** in its installer). Tested on Windows 11 with Python
3.10.

1. Get the code: `git clone https://github.com/hmAdil/clawd-pet`, or use **Code → Download
   ZIP** on this page and unzip it.
2. Open PowerShell in that folder and build him. The first build downloads what it needs,
   so be online and give it a few minutes:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\build.ps1
   ```

3. Add him to the Start menu. It asks whether he should start at sign-in and follow Claude
   Code:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```

4. Open **Clawd** from the Start menu. Right-click him for everything he can do.

Keep the folder where it is, because the Start menu entry points into it. To update, run
`git pull` and build again. To remove him, run `install.ps1` the same way with `-Uninstall`
on the end.

He stands on your taskbar and climbs your windows, ducks for fullscreen ones, visits
desktop icons (while they're shown), gets a fright from a new wallpaper and follows Claude
Code, as on Linux. The pet listens on a named pipe, `\\.\pipe\clawd-pet-<user>`, which
takes the same JSON commands as the Linux socket.

## Install (Linux)

These steps install Mel Boro's original, which is the one to use on Linux.

```bash
git clone https://github.com/ItzSkyeYT/clawd-pet
cd clawd-pet
./install.sh
```

The installer finds PyQt6, or installs it with your package manager (asking first), or,
if it can't, sets up a copy just for Clawd. It adds a `clawd-pet` command and an entry in
your app menu, then asks about starting at login, the Claude Code hooks and, on GNOME, the
helper extension. Nothing is copied: he runs from the folder you cloned, so `git pull`
updates him. `./install.sh --uninstall` takes it all out again.

By hand, he only needs Python 3 and PyQt6:

```bash
sudo pacman -S python-pyqt6       # Arch, CachyOS, Manjaro
sudo apt install python3-pyqt6    # Debian 12+, Ubuntu 22.04+
sudo dnf install python3-pyqt6    # Fedora
sudo zypper install python3-PyQt6 # openSUSE
python3 claude_pet.py
```

Tick **Start at login** in his right-click menu to have him come back each time. Only one
Clawd runs at a time: starting him again brings the running one back into view (handy on
desktops without a system tray).

### Windows

He needs Python 3 and PyQt6. In PowerShell:

```powershell
git clone https://github.com/ItzSkyeYT/clawd-pet
cd clawd-pet
python -m venv .venv
.\.venv\Scripts\python -m pip install PyQt6
.\.venv\Scripts\pythonw claude_pet.py
```

For the Claude Code hooks, run `.\.venv\Scripts\python tools\install_hooks.py` (or use
the button in his Settings). On Windows they're written with the full path to Python,
so the Microsoft Store's `python3` stub never gets in the way.

Tick **Start at login** in his right-click menu (or in Settings): it puts a `Clawd`
shortcut in your Startup folder, which starts him without a console window each time
you sign in, and one in the Start menu, which stays when you untick it so you can
still start him by hand.

On Windows he walks the taskbar, roams between monitors, grabs and follows the pointer,
and follows Claude Code. He can't see other apps' windows yet, so no climbing them.

### Desktops

He runs on any Linux desktop with X11, or Wayland with XWayland: on Wayland he runs
himself through XWayland, because a pet has to place its own window and Wayland doesn't
allow that (the programs he opens get the normal environment back). What he can see of
your desktop depends on what it tells him:

| Desktop | The pointer | Windows to climb | Desktop icons | Wallpaper frights |
|---|:---:|:---:|:---:|:---:|
| KDE Plasma, Wayland | ✓ (a KWin script) | ✓ | ✓ | ✓ |
| KDE Plasma, X11 | ✓ | ✓ | ✓ | ✓ |
| GNOME, Wayland | ✓ with the helper extension | ✓ with the helper extension | | ✓ |
| X11: GNOME, Cinnamon, MATE, XFCE, Budgie, LXQt, i3... | ✓ | ✓ | | ✓ (not LXQt, i3) |
| Hyprland | ✓ | ✓ | | |
| Sway | over X11 apps only | ✓ | | |
| Other Wayland desktops | over X11 apps only | | | |
| Windows 10, 11 | ✓ | | | |

On GNOME's Wayland session an X11 app can't see the pointer over other apps, nor their
windows, so [a small GNOME Shell extension](gnome/clawd-pet@itzskyeyt.github.io) reports
them (positions and sizes only, never titles or contents). The installer offers it; GNOME
loads new extensions at your next login. Without it he still lives on your taskbar and
does everything else. KDE gets the same from a KWin script he loads himself, Hyprland and
Sway from their own IPC, X11 desktops from the window manager's standard properties.
Desktop icons come from Plasma's layout, which no other desktop publishes.

## What he does

### On his own

When Claude Code isn't busy and you're not playing with him, he gets on with his day.
How often is up to you (Calm, Normal or Lively), and after five quiet minutes he winds
down: longer rests, more naps.

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/idle.gif" width="260" alt=""><br><sub>Idle: blinks and looks about</sub></td>
<td align="center" valign="bottom"><img src="docs/media/wave.gif" width="260" alt=""><br><sub>Wave</sub></td>
<td align="center" valign="bottom"><img src="docs/media/jump.gif" width="260" alt=""><br><sub>Jump</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/jump_happy.gif" width="260" alt=""><br><sub>Happy jump</sub></td>
<td align="center" valign="bottom"><img src="docs/media/dance.gif" width="260" alt=""><br><sub>Dance</sub></td>
<td align="center" valign="bottom"><img src="docs/media/laptop.gif" width="260" alt=""><br><sub>Laptop</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/sparkler.gif" width="260" alt=""><br><sub>Sparkler</sub></td>
<td align="center" valign="bottom"><img src="docs/media/sleep.gif" width="260" alt=""><br><sub>Nap</sub></td>
<td align="center" valign="bottom"><img src="docs/media/yawn.gif" width="260" alt=""><br><sub>Yawn and stretch</sub></td>
</tr>
</table>

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/walk.gif" width="400" alt=""><br><sub>Walk</sub></td>
<td align="center" valign="bottom"><img src="docs/media/lurk.gif" width="400" alt=""><br><sub>Peek in from the edge of the screen</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="docs/media/cloud.gif" width="641" alt=""><br><sub>Ride his cloud</sub></td>
</tr>
<tr>
<td align="center" colspan="2"><img src="docs/media/race.gif" width="669" alt=""><br><sub>Go karting</sub></td>
</tr>
</table>

### With Claude Code

With the [hooks](#claude-code-hooks) installed he follows what Claude Code is doing,
tool by tool, and it always comes first: he drops whatever he was up to.

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/work.gif" width="260" alt=""><br><sub>Typing while it writes code</sub></td>
<td align="center" valign="bottom"><img src="docs/media/work_read.gif" width="260" alt=""><br><sub>Reading glasses while it reads files</sub></td>
<td align="center" valign="bottom"><img src="docs/media/work_search.gif" width="260" alt=""><br><sub>A magnifying glass while it searches</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/work_web.gif" width="260" alt=""><br><sub>Up on his cloud while it browses the web</sub></td>
<td align="center" valign="bottom"><img src="docs/media/attention.gif" width="260" alt=""><br><sub>Waving you over when it needs a permission</sub></td>
<td align="center" valign="bottom"><img src="docs/media/celebrate.gif" width="260" alt=""><br><sub>Party hat and confetti when it's done</sub></td>
</tr>
</table>

Clicking him opens the Claude app's Code tab, straight to the session that's waiting on
you if there is one (or a terminal running `claude`, without the app).

<img src="docs/media/status_bubble.gif" align="right" width="400" alt="Clawd typing at his laptop, with a bubble over his head: clawd-pet is editing, line-tangle has just finished">

**A status bubble over his head** lists every session, by its folder's name:

- <img src="https://img.shields.io/badge/-working-d97757?style=flat-square" alt="working"> a spinner and the tool it's using
- <img src="https://img.shields.io/badge/-needs%20you-f2b544?style=flat-square" alt="needs you"> waiting on a permission
- <img src="https://img.shields.io/badge/-done-7fc77f?style=flat-square" alt="done"> finished (or failed), for a minute

It keeps out of the way of the pointer while he hangs off it, hides for fullscreen
apps, and goes when there's nothing to list. Turn it off from his right-click menu
(**Session status bubble**) or in Settings.

<br clear="right">

### Around your desktop

He roams between monitors and treats your windows as furniture: he walks along their
tops, rides them when you move them, walks straight up their sides (or throws up a rope
and climbs it) and jumps from one to the next. Coming down from anywhere high, he floats down under an umbrella or a parachute.

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/ladder.gif" width="360" alt=""><br><sub>A ladder up (or down) to the next screen</sub></td>
<td align="center" valign="bottom"><img src="docs/media/leap.gif" width="395" alt=""><br><sub>Or a leap</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/perch.gif" width="404" alt=""><br><sub>Hop up onto a window</sub></td>
<td align="center" valign="bottom"><img src="docs/media/ride_window.gif" width="400" alt=""><br><sub>Ride a window you move</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/climb_window.gif" width="404" alt=""><br><sub>Walk straight up its side</sub></td>
<td align="center" valign="bottom"><img src="docs/media/climb_rope.gif" width="404" alt=""><br><sub>Or throw up a rope and climb it</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/climb_down.gif" width="344" alt=""><br><sub>Walk back down, head first</sub></td>
<td align="center" valign="bottom"><img src="docs/media/rappel.gif" width="300" alt=""><br><sub>Or rappel down</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/window_jump.gif" width="392" alt=""><br><sub>Jump from window to window</sub></td>
<td align="center" valign="bottom"><img src="docs/media/ladder_window.gif" width="404" alt=""><br><sub>A ladder up to a window out of reach</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/umbrella.gif" width="377" alt=""><br><sub>Float down under an umbrella</sub></td>
<td align="center" valign="bottom"><img src="docs/media/parachute.gif" width="408" alt=""><br><sub>From higher up: skydive, then pull the cord</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/visit.gif" width="334" alt=""><br><sub>Check out a desktop icon: puzzled, a poke,<br>the magnifying glass, a verdict</sub></td>
<td align="center" valign="bottom"><img src="docs/media/read.gif" width="333" alt=""><br><sub>Pull a page from a desktop folder<br>and read it like a story</sub></td>
</tr>
</table>

He ducks out of sight while something is fullscreen on his screen, and a new wallpaper
(a slideshow turning over, say) gives him a fright.

### With you

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/watch.gif" width="400" alt=""><br><sub>He watches the pointer</sub></td>
<td align="center" valign="bottom"><img src="docs/media/petting.gif" width="400" alt=""><br><sub>Pet him: hearts, then a dance</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/grab.gif" width="400" alt=""><br><sub>Hold the pointer above him and he grabs it<br>(shake it to get him off)</sub></td>
<td align="center" valign="bottom"><img src="docs/media/spin.gif" width="403" alt=""><br><sub>Whirl it and he spins right round,<br>and sees stars</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/throw.gif" width="366" alt=""><br><sub>Pick him up and throw him</sub></td>
<td align="center" valign="bottom"><img src="docs/media/drop_folder.gif" width="400" alt=""><br><sub>Drop a folder on him to start<br>a Claude Code session there</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/arrive.gif" width="208" alt=""><br><sub>Start him and he skydives in,<br>then pulls the cord</sub></td>
<td align="center" valign="bottom"><img src="docs/media/goodbye.gif" width="260" alt=""><br><sub>Quit him and he goes the way that emoji does:<br>a wail, then dust</sub></td>
</tr>
</table>

### Time and seasons

From the clock: sleepier at night, a stretch and a coffee in the morning, and a hat for
the season.

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/nightcap.gif" width="260" alt=""><br><sub>His nightcap, all night</sub></td>
<td align="center" valign="bottom"><img src="docs/media/morning.gif" width="260" alt=""><br><sub>Good morning: a stretch and a coffee</sub></td>
<td align="center" valign="bottom"><img src="docs/media/santa.gif" width="260" alt=""><br><sub>A Santa hat in December</sub></td>
</tr>
</table>

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/halloween.gif" width="400" alt=""><br><sub>A pumpkin and bats before Halloween</sub></td>
<td align="center" valign="bottom"><img src="docs/media/new_year.gif" width="400" alt=""><br><sub>New Year: party hat, confetti, a dance</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/hats.gif" width="260" alt=""><br><sub>Hats change with a flourish</sub></td>
<td align="center" valign="bottom"><img src="docs/media/birthday.gif" width="528" alt=""><br><sub>Your birthday (set it in Settings): he grows to twice his size,<br>then balloons, a banner, a cake with candles, a wish</sub></td>
</tr>
</table>

### Reminders

A reminder stays up until you press its **Done** button: through dragging, fullscreen and
even a restart. He comes to the middle of the screen you're working on (climbing the
ladder if he has to), makes a fuss for two minutes, then waits quietly.

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/water.gif" width="400" alt=""><br><sub>Water: a bottle held out until you press Done,<br>then he has a drink</sub></td>
<td align="center" valign="bottom"><img src="docs/media/break.gif" width="400" alt=""><br><sub>A break: then a coffee with you</sub></td>
</tr>
</table>

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/startled.gif" width="260" alt=""><br><sub>A new wallpaper gives him a fright</sub></td>
<td align="center" valign="bottom"><img src="docs/media/settings_scene.gif" width="260" alt=""><br><sub>Open his settings and he reads along,<br>reacting to every change</sub></td>
</tr>
</table>

## Controls

| Do this | And |
|---|---|
| **Left-click** | Open Claude Code (the Code tab of the Claude app, or `claude` in a terminal) |
| **Right-click** | His menu: Claude Code, Play (every scene above), hat, size, quiet mode, settings, start at login, restart, quit |
| **Start him** | He skydives in over the top of the screen and lands under his parachute (not on a restart) |
| **Quit** | He wails and crumbles to dust first. Quit again to skip it, or turn it off in Settings |
| **Drag** | Pick him up. Let go and he falls; throw him and he bounces |
| **Pet** | Move the pointer back and forth over him |
| **Hold the pointer above him** | He grabs it. Whirl it round, or shake it to get him off (on Windows, pressing the wheel does too) |
| **Drop a folder on him** | A new Claude Code session in that folder |
| **Tray icon** | Click to hide or show him |

**Play goes and does it.** Pick "Hop down from a window" while he's on the floor and he
climbs onto one first; pick "Check out a desktop icon" on a screen without icons and he
takes the ladder over to the one that has them. If there's nothing to do it with, you
get a puzzled "?".

## Settings

<img src="docs/media/settings.png" align="right" width="380" alt="Clawd's settings dialog">

Right-click → **Settings…** Everything applies at once.

- **How he behaves**: how lively he is (Lively means barely a second's rest between
  scenes), his size, and quiet mode (he stays put; Claude Code still shows)
- **What he does on his own**: untick what you'd rather he didn't do by himself. The
  Play menu keeps everything
- **Reactions**: watching the pointer, being petted, grabbing the pointer, ducking out
  of fullscreen apps, dropping in when he starts, his goodbye when you quit him
- **Time and seasons**: night and morning hours, holiday hats, a birthday party, or
  pick a hat to wear all the time
- **Reminders**: how often you'd like to be told to take a break, or drink some water
- **Claude Code**: follow it or not (without touching the hooks), install or remove the
  hooks, start at login, and the session status bubble

<br clear="right">

## Claude Code hooks

```bash
python3 tools/install_hooks.py            # adds them to ~/.claude/settings.json
python3 tools/install_hooks.py --remove   # takes them out again
```

The hooks are asynchronous, so they can't slow Claude Code down, and `clawd_hook.py`
sends only event, tool and session names, plus the name of the session's folder for the
status bubble (never the full path, your prompts, files or commands), over a local
socket at `$XDG_RUNTIME_DIR/clawd-pet.sock`, or the named pipe `\\.\pipe\clawd-pet` on
Windows. The settings dialog can install them too.

The socket also takes commands, handy for scripts and testing:

```bash
echo '{"cmd": "play", "action": "dance"}' | nc -U "$XDG_RUNTIME_DIR/clawd-pet.sock"   # OpenBSD netcat
echo '{"cmd": "play", "action": "dance"}' | socat - "UNIX-CONNECT:$XDG_RUNTIME_DIR/clawd-pet.sock"
```

On Windows, write to the pipe from Python:

```powershell
'{"cmd": "play", "action": "dance"}' | python -c "import sys; open(r'\\.\pipe\clawd-pet','wb').write(sys.stdin.buffer.read())"
```

`status`, `restart` (he re-execs himself, which also picks up code changes) and
`set` (any setting, e.g. `{"cmd": "set", "pref": "quiet", "value": true}`) work too.

## How it works

- One Python file, [`claude_pet.py`](claude_pet.py), and PyQt6. His window is shaped to
  his pixels, so clicks go through everywhere else.
- Sprites are text: [`sprites/clawd.json`](sprites/clawd.json) holds the traced official
  frames as rows of palette keys, and [`sprites/extras.py`](sprites/extras.py) and
  [`sprites/birthday.py`](sprites/birthday.py) the hand-drawn extras, read as plain data.
- Behaviours are generators that yield how long to wait; the physics (gravity, bounces,
  swinging from the pointer, the parachute) runs in small fixed steps, whatever the
  frame rate.
- Your windows and the pointer come from whatever your desktop offers (see
  [Desktops](#desktops)): a KWin script or the GNOME extension over D-Bus, Hyprland's and
  Sway's IPC sockets, or X11's EWMH properties read straight from libX11.
- More detail in [ARCHITECTURE.md](ARCHITECTURE.md).

## Development

```bash
python3 -m unittest discover -s tests -v   # offscreen, nothing appears on screen
node gnome/test.mjs                        # the GNOME extension, against a fake GNOME Shell
python3 tools/make_media.py                # redraws every GIF in this README
python3 tools/make_banner.py               # the banner and the status bubble GIF
```

The tests run the real behaviours on a fake two-screen desktop. The GIFs are made the
same way, on a mock desktop, so they only change when Clawd does.
`tools/fetch_official.py` and `tools/trace_official.py` download the official Clawd
GIFs and trace them into `sprites/clawd.json`.

## License

The code is [MIT](LICENSE): use it however you like. The artwork (the sprites, and the
GIFs in this README) is not: it's all rights reserved, and using it anywhere but Clawd
itself needs my permission. [LICENSE-ASSETS.md](LICENSE-ASSETS.md) has the details.
Clawd himself belongs to Anthropic.

This fork doesn't change those terms. Please don't pass the artwork or a built copy of him
around outside GitHub forks without Mel Boro's permission. Build your own instead.
