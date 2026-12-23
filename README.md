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

Every animation is traced pixel for pixel from Anthropic's official Clawd art, so he
moves the way he does in the Claude apps. The rest (hats, props, the umbrella, the
birthday cake) is drawn on the same pixel grid, in the same palette.

> Unofficial fan project. Clawd and his artwork belong to Anthropic; this project isn't
> affiliated with or endorsed by Anthropic.

<p align="center">
<a href="https://github.com/duckop102"><img src="https://github.com/duckop102.png?size=80" width="40" height="40" alt="duckop102"></a> <a href="https://github.com/hmAdil"><img src="https://github.com/hmAdil.png?size=80" width="40" height="40" alt="hmAdil"></a> <a href="https://github.com/fugaiii"><img src="https://github.com/fugaiii.png?size=80" width="40" height="40" alt="fugaiii"></a><br>
<sub>Windows, the status bubble and the whole <a href="#playtime">playtime</a> come from
<a href="https://github.com/duckop102"><b>duckop102</b></a> and
<a href="https://github.com/hmAdil"><b>hmAdil</b></a>, and Clawd playing in the snow from an idea
by <a href="https://github.com/fugaiii"><b>fugaiii</b></a>. <a href="#thanks">Thank you!</a></sub>
</p>

- [Install](#install): [Linux](#linux) · [Windows](#windows)
- [What he does](#what-he-does): [on his own](#on-his-own) · [playtime](#playtime) ·
  [with Claude Code](#with-claude-code) · [around your desktop](#around-your-desktop) ·
  [with you](#with-you) · [time and seasons](#time-and-seasons) · [Snowhush](#snowhush) ·
  [reminders](#reminders)
- [Controls](#controls) · [Settings](#settings) · [Claude Code hooks](#claude-code-hooks)
- [How it works](#how-it-works) · [Development](#development) · [Thanks](#thanks) ·
  [License](#license)

## Install

### Linux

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

<sub><a href="https://github.com/duckop102"><img src="https://github.com/duckop102.png?size=40" width="20" height="20" alt="duckop102"></a> <a href="https://github.com/hmAdil"><img src="https://github.com/hmAdil.png?size=40" width="20" height="20" alt="hmAdil"></a> Ported by <a href="https://github.com/duckop102">duckop102</a>
(running from the source, Start at login, the hooks' command) and
<a href="https://github.com/hmAdil">hmAdil</a> (the named pipe, your windows, desktop icons and
wallpaper, <code>Clawd.exe</code>).</sub>

He runs on Windows 10 and 11 with Python 3.10 or newer (tick **Add python.exe to PATH**
in its installer), two ways.

**From the source**, in PowerShell:

```powershell
git clone https://github.com/ItzSkyeYT/clawd-pet
cd clawd-pet
python -m venv .venv
.\.venv\Scripts\python -m pip install PyQt6
.\.venv\Scripts\pythonw claude_pet.py
```

For the Claude Code hooks, run `.\.venv\Scripts\python tools\install_hooks.py` (or use the
button in his Settings). On Windows they're written with the full path to Python, so the
Microsoft Store's `python3` stub never gets in the way.

**As `Clawd.exe`**, built from the same folder: `build.ps1` packages him (downloading
PyQt6, PyInstaller and the bits that read the song's name the first time, so be online),
and `install.ps1` puts him in the Start menu, asking whether he should start at sign-in
and follow Claude Code:

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

Keep the folder where it is, since the Start menu entry points into it. To update, `git
pull` and build again; `install.ps1 -Uninstall` takes him out again.

Either way, **Start at login** in his menu puts a `Clawd` shortcut in your Startup folder
(no console window), and one in the Start menu that stays when you untick it. On Windows
he walks your taskbar, climbs your windows, ducks for fullscreen ones, visits your
desktop icons, gets a fright from a new wallpaper and follows Claude Code, as on Linux.
He listens on the named pipe `\\.\pipe\clawd-pet-<your user name>`, which takes the same
commands as the Linux socket.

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
| Windows 10, 11 | ✓ | ✓ | ✓ | ✓ |

On GNOME's Wayland session an X11 app can't see the pointer over other apps, nor their
windows, so [a small GNOME Shell extension](gnome/clawd-pet@itzskyeyt.github.io) reports
them (positions and sizes only, never titles or contents). The installer offers it; GNOME
loads new extensions at your next login. Without it he still lives on your taskbar and
does everything else. KDE gets the same from a KWin script he loads himself, Hyprland and
Sway from their own IPC, X11 desktops from the window manager's standard properties.
Desktop icons come from Plasma's layout, which no other desktop publishes. Where nothing
reports the pointer on Wayland he doesn't grab it, since he'd only see it over himself.

If he seems lost on Wayland (no windows to climb, the pointer missed), start him from a
terminal and see what he says there, or ask him while he runs:

```
python3 -c "import socket,os,json;s=socket.socket(socket.AF_UNIX);s.connect(os.environ['XDG_RUNTIME_DIR']+'/clawd-pet.sock');s.sendall(b'{\"cmd\":\"status\"}\n');print(json.loads(s.makefile().readline())['feed'])"
```

`notes` says what went wrong getting the desktop's reports going, and `heard` how many came.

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
<tr>
<td align="center" valign="bottom" colspan="3"><img src="docs/media/snooze.gif" width="260" alt="">&nbsp;<img src="docs/media/stretches.gif" width="260" alt=""><br><sub>Dozes off on his feet, and stretches when he wakes, as in the Claude app</sub></td>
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

### Playtime

<sub><a href="https://github.com/hmAdil"><img src="https://github.com/hmAdil.png?size=40" width="20" height="20" alt="hmAdil"></a> All of it written and drawn by <a href="https://github.com/hmAdil">hmAdil</a>:
the flower bed, toys, visitors, moods, music, focus sessions, his bed and his screen
antics.</sub>

Around him on the desktop, while no window is in the way:

- **A flower bed** grows from seed to bloom; he waters and weeds it. Click it to water,
  drag it somewhere else. Flowers droop when they're thirsty and never die. Now and then
  he brings you one: click him to take it (**Flower collection…** in his menu keeps them).
- **Toys**: a ball, cookies, hide and seek, fishing off the taskbar. And **visitors**:
  butterflies, bees, a snail, the odd shower. His **bed**, for his naps.
- **Screen antics**: he inspects your taskbar, climbs the side of the screen and hangs
  upside down from the top.
- **Moods**: happy, playful, bored, sleepy, grumpy, proud; a little bubble says when he's
  bored or grumpy.
- **Music**: while something plays he puts his headphones on. With windows open he sits
  beside you and studies, nodding along; on a clear desktop he dances, sometimes with a
  guitar, drums or a microphone, and after a few songs a disco ball comes down. He says
  each new song's name. On Windows he also sways to soft parts, leaps to big ones and
  dozes off to three minutes of quiet music, from the speaker level (never the sound
  itself); on Linux he goes by what your player says over MPRIS (Spotify, browsers, VLC...),
  so it's a steady beat. Song names stay in memory, never saved or sent anywhere.
- **A focus session**: 10, 25 or 50 minutes from his menu. He studies with you, and
  finishing makes a flower bloom.
- **Battery**: sluggish when it's low, cheering when you plug in.

Each has its switch under **Settings → Playtime**; **Non-stop** under how lively he is
keeps him always up to something (or asleep). The Play menu stays open, so you can try
one thing after another.

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/pt_garden.gif" width="348" alt=""><br><sub>He looks after the flower bed</sub></td>
<td align="center" valign="bottom"><img src="docs/media/pt_rain.gif" width="366" alt=""><br><sub>Rain on the garden, and his umbrella</sub></td>
</tr>
<tr>
<td align="center" valign="bottom" colspan="2"><img src="docs/media/pt_gift.gif" width="707" alt=""><br><sub>He brings you a flower</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/pt_snack.gif" width="348" alt=""><br><sub>A cookie</sub></td>
<td align="center" valign="bottom"><img src="docs/media/pt_fishing.gif" width="348" alt=""><br><sub>Fishing off the taskbar</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/pt_groove.gif" width="380" alt=""><br><sub>Headphones on, dancing to your music</sub></td>
<td align="center" valign="bottom"><img src="docs/media/pt_band.gif" width="396" alt=""><br><sub>A band, with a microphone</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/pt_study.gif" width="455" alt=""><br><sub>Studying beside you, nodding along</sub></td>
<td align="center" valign="bottom"><img src="docs/media/pt_lullaby.gif" width="384" alt=""><br><sub>Quiet music: a lullaby, in his bed</sub></td>
</tr>
<tr>
<td align="center" valign="bottom" colspan="2"><img src="docs/media/pt_disco.gif" width="860" alt=""><br><sub>A few songs in: disco!</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/pt_charged.gif" width="364" alt=""><br><sub>Plugged back in</sub></td>
<td align="center" valign="bottom"><img src="docs/media/pt_pebble.gif" width="348" alt=""><br><sub>Kicking a pebble</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/pt_chase.gif" width="380" alt=""><br><sub>Chasing a butterfly</sub></td>
<td align="center" valign="bottom"><img src="docs/media/pt_taskbar.gif" width="348" alt=""><br><sub>Inspecting the taskbar</sub></td>
</tr>
<tr>
<td align="center" valign="bottom" colspan="2"><img src="docs/media/pt_strut.gif" width="520" alt=""><br><sub>Showing off</sub></td>
</tr>
<tr>
<td align="center" valign="bottom"><img src="docs/media/pt_confused.gif" width="380" alt=""><br><sub>Wondering what you're doing</sub></td>
<td align="center" valign="bottom"><img src="docs/media/pt_sigh.gif" width="348" alt=""><br><sub>Bored</sub></td>
</tr>
<tr>
<td align="center" valign="bottom" colspan="2"><img src="docs/media/pt_ball.gif" width="860" alt=""><br><sub>Throw him a ball</sub></td>
</tr>
</table>

<sub>All of these are hmAdil's: the scenes, the art and the ideas. Thank you! The GIFs are drawn by <code>tools/make_media.py</code> like the rest.</sub>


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

**A status bubble over his head** lists every session, by its folder's name
<sub>(<a href="https://github.com/duckop102"><img src="https://github.com/duckop102.png?size=32" width="16" height="16" alt="duckop102"></a> by <a href="https://github.com/duckop102">duckop102</a>)</sub>:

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
the season. In December and January (or while Snowhush lets it snow) he builds snowmen and
goes ice skating, as he does on the Claude app's prompt box over the holidays; Play has
both all year.

<table>
<tr>
<td align="center" valign="bottom"><img src="docs/media/nightcap.gif" width="260" alt=""><br><sub>His nightcap, all night</sub></td>
<td align="center" valign="bottom"><img src="docs/media/morning.gif" width="260" alt=""><br><sub>Good morning: a stretch and a coffee</sub></td>
<td align="center" valign="bottom"><img src="docs/media/santa.gif" width="260" alt=""><br><sub>A Santa hat in December</sub></td>
</tr>
</table>

<table>
<tr>
<td align="center"><img src="docs/media/snowman.gif" width="260" alt=""><br><sub>In winter he builds a snowman, and it melts on him</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/media/skate.gif" width="706" alt=""><br><sub>And goes ice skating in his bobble hat</sub></td>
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

### Snowhush

<sub><a href="https://github.com/fugaiii"><img src="https://github.com/fugaiii.png?size=40" width="20" height="20" alt="fugaiii"></a> Asked for by <a href="https://github.com/fugaiii">fugaiii</a>
(<a href="https://github.com/ItzSkyeYT/clawd-pet/issues/2">#2</a>).</sub>

<img src="docs/media/snowhush.gif" align="right" width="178" alt="Clawd in his Santa hat: snow piles on it, he shakes it off, then catches flakes on his head">

With [Snowhush](https://github.com/mbezruchko/Snowhush) letting snow fall on your desktop,
it falls past him rather than piling up on his invisible box, and he plays in it: he
catches flakes on the top of his head, and lets them pile up there (or on his Santa hat)
until he notices and shakes it all off. In autumn leaves, rain or cherry blossom mode,
it's leaves, raindrops or petals. He reads its mode from its settings; the switch is
under **Settings → Reactions**, and Play has both.

<br clear="right">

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
- **Playtime**: the flower bed, visitors, moods, music, song names and the battery
- **Reactions**: watching the pointer, being petted, grabbing the pointer, ducking out
  of fullscreen apps, dropping in when he starts, playing in Snowhush's weather, his
  goodbye when you quit him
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
socket at `$XDG_RUNTIME_DIR/clawd-pet.sock`, or the named pipe
`\\.\pipe\clawd-pet-<your user name>` on Windows. The settings dialog can install them too.

The socket also takes commands, handy for scripts and testing:

```bash
echo '{"cmd": "play", "action": "dance"}' | nc -U "$XDG_RUNTIME_DIR/clawd-pet.sock"   # OpenBSD netcat
echo '{"cmd": "play", "action": "dance"}' | socat - "UNIX-CONNECT:$XDG_RUNTIME_DIR/clawd-pet.sock"
```

On Windows, from Python in his folder:

```powershell
python -c "import clawd_hook as h; s = h.connect(h.socket_path(), 1); s.sendall(b'{\"cmd\": \"play\", \"action\": \"dance\"}\n')"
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

## Thanks

Clawd got a lot bigger thanks to the people who forked him and built on him. Thank you,
all three of you!

<table>
<tr>
<td align="center" width="33%" valign="top"><a href="https://github.com/duckop102"><img src="https://github.com/duckop102.png?size=160" width="80" height="80" alt="duckop102"></a><br><b><a href="https://github.com/duckop102">duckop102</a></b><br><sub>
Got him running on Windows from the source: his hooks reaching him there, Start at login
with a proper shortcut, the Microsoft Store's <code>python3</code> stub out of the way.
Gave him the <b>status bubble</b> listing your Claude Code sessions, made hanging off the
pointer smooth (60 moves a second instead of 9), let a wheel click shake him off, and drew
the banner at the top of this page.</sub></td>
<td align="center" width="33%" valign="top"><a href="https://github.com/hmAdil"><img src="https://github.com/hmAdil.png?size=160" width="80" height="80" alt="hmAdil"></a><br><b><a href="https://github.com/hmAdil">hmAdil</a></b><br><sub>
Taught him to see your windows, desktop icons and wallpaper on Windows, gave his hooks a
named pipe that never holds Claude Code up, and packaged him as <code>Clawd.exe</code>. Then wrote and drew the whole <b>playtime</b>: the flower bed he
tends and the flowers he brings you, the ball, cookies, hide and seek and fishing,
butterflies, bees, a snail and rain, his moods, headphones and dancing to your music
(a band! a disco!), focus sessions, the battery, his bed, and climbing the edges of the
screen.</sub></td>
<td align="center" width="33%" valign="top"><a href="https://github.com/fugaiii"><img src="https://github.com/fugaiii.png?size=160" width="80" height="80" alt="fugaiii"></a><br><b><a href="https://github.com/fugaiii">fugaiii</a></b><br><sub>
Asked for <a href="https://github.com/mbezruchko/Snowhush">Snowhush</a> to get along with
him (<a href="https://github.com/ItzSkyeYT/clawd-pet/issues/2">#2</a>): snow no longer
piles up in mid-air above him, and he catches it and shakes it off his Santa hat.</sub></td>
</tr>
</table>

## License

The code is [MIT](LICENSE): use it however you like. The artwork (the sprites, and the
GIFs in this README) is not: it's all rights reserved, and using it anywhere but Clawd
itself needs my permission. [LICENSE-ASSETS.md](LICENSE-ASSETS.md) has the details.
Clawd himself belongs to Anthropic.

The playtime's art (`sprites/playthings.py`, and his bed in `sprites/extras.py`) was
drawn by hmAdil: it's shared on the same terms, and permission to use it anywhere else
is theirs to give.
