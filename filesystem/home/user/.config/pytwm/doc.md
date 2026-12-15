# pytwm

pytwm is a tiling window manager for X11, written in Python, with a program launcher, status bar, screen lock and notifications.

| File | What it is |
|---|---|
| `~/.config/pytwm/pref.py` | your settings |
| `~/.config/pytwm/parts.py` | the status bar, menus, layouts and watchers |
| `~/.config/pytwm/pytwm.py` | the window manager |
| `~/.config/pytwm/doc.md` | this document; system menu → Help shows it in the browser, styled by `doc.css` |
| `~/.config/pytwm/monitors.sh` | monitor layout: resolution, position, on / off (system menu → Display) |
| `~/.config/pytwm/requirements.txt` | Python packages, installed in `~/.local/share/pytwm/venv` |

Saving `pref.py`, `parts.py` or `pytwm.py` restarts pytwm in place. Windows stay where they are.

Keys are set in `keys()` in `pref.py` and `window_keys()` in `parts.py`, so this document names functions, not keys. [Your keys](#your-keys) lists them as they are set now. Holding Super shows them too.

## Contents

- [Your keys](#your-keys)
- [Editing pref.py](#editing-prefpy)
- [Appearance](#appearance)
- [Programs](#programs)
- [Keys](#keys)
- [Workspaces and rules](#workspaces-and-rules)
- [Layouts](#layouts)
- [Autostart](#autostart)
- [Status](#status)
- [Menus](#menus)
- [Watchers](#watchers)
- [Functions for pref.py](#functions-for-prefpy)
- [What happens when you save](#what-happens-when-you-save)
- [Testing in a window](#testing-in-a-window)
- [How it runs](#how-it-runs)
- [Updating](#updating)

## Your keys

The keys and mouse buttons set now in `pref.py` and `parts.py`; the Help page makes this list again when you save them. Change them as [Keys](#keys) says.

<!-- keys -->

## Editing pref.py

`pref.py` is plain Python. Its sections: Appearance, Programs, Keys, Workspaces and rules, Layouts, Autostart. The status bar, the menus, `layouts()`, the window keys, the mouse buttons and the settings that rarely change (`snap`, `resizehints`, `session_display`, `autoreload`, ...) are in `parts.py`. Every setting in this document can be set in `pref.py`, whichever file it is in now.

`parts.py` is loaded first, into the same namespace: `pref.py` can use everything in it and replace any of it by defining something with the same name. To change the status or the system menu, copy `status()` or `system_menu()` into `pref.py` and edit it there. `setup.sh` updates `parts.py`, so changes made in it directly are lost.

pytwm's functions can be used in `pref.py` without an import. If a setting has the same name as one of them, the bar tells you to rename it.

System menu → Configuration files opens `pref.py`, `~/.bashrc` and the helix and alacritty configs. `setup.sh` keeps your helix and alacritty configs; it only copies them when they are missing.

## Appearance

### Colors and fonts

| Setting | Used for |
|---|---|
| `background` | bar and menu background |
| `border` | border of unfocused windows |
| `text` | bar and menu text |
| `text_active` | text on the selected workspace, focused title and selected menu item |
| `accent` | selected workspace, focused title and border, lock while typing |
| `colors` | `"norm"`, `"sel"`, `"urgent"` and `"dim"` (empty workspaces, when all are shown), each `(text, background, border)`; made from the colors above, in `parts.py` |
| `fonts` | e.g. `["monospace:size=9"]`; the first is the main font, the rest are fallbacks |
| `dpi` | size of text and GTK apps: `"auto"` works it out from the monitors, `96` is normal, `192` doubles it, `None` leaves it to `~/.Xresources` |

Colors are `"#rrggbb"`. Fonts are `"family:size=N"`.

GTK apps scale their widgets, icons and cursor by the whole number nearest `dpi / 96` (2 at 192), so they keep their proportions; the text follows `dpi` exactly (`168` gives 2× widgets with 1.75× text).

With `dpi = "auto"`, each monitor that is on gets a scale of 1, 2 or 3 from its pixel density (a laptop panel aims a little denser, as it is seen from closer). X has one size for apps on all monitors, so the largest scale is used, and xrandr draws the other monitors larger (`--scale 2x2` on a plain monitor next to a 2× laptop) so apps look the same size on every monitor, a little softer on those. When monitors are turned on or off and the scale changes, pytwm restarts in place at the new size; apps already open keep their size until you start them again.

### Bar and windows

| Setting | What it does |
|---|---|
| `borderpx` | border width in pixels |
| `gaps` | pixels between windows and around the screen edge |
| `snap` | distance at which a dragged window snaps to the edge |
| `showbar` | `False` hides the bar |
| `topbar` | `False` puts the bar at the bottom |
| `bar_title` | `True` shows the focused window's title in the middle of the bar |
| `hide_vacant_workspaces` | `True` shows only workspaces with windows and the ones in view |

### Wallpaper

```python
wallpaper = "~/Pictures/mountains.jpg"    # a picture, or a color like "#222222"; None: not set
wallpaper_mode = "fill"                   # fill, fit, stretch, center or tile
```

`fill` covers the screen and crops; `fit` shows the whole picture; `stretch` distorts it to fit; `center` uses its own size; `tile` repeats it.

### Menus

Menus use `fonts` and `colors`, unless you set `menufont` or `menu_colors = {"norm": (fg, bg), "sel": (fg, bg), "out": (fg, bg)}`.

| Setting | What it does |
|---|---|
| `menu_lines` | `0`: one line; `10`: a list of 10 items |
| `menu_wide` | `False`: menus open on the bar, where notifications show; `True`: across the screen |
| `menu_topbar` | `False` puts wide menus at the bottom |
| `menu_prompt` | text before the launcher's list (`"Exec:"`); `None` for none |
| `menu_case_insensitive` | `True` ignores case when filtering; `False` matches case (the launcher always ignores it) |
| `menu_worddelimiters` | characters that separate words for Ctrl+w |

Keys in a menu:

| Key | What it does |
|---|---|
| typing | filters the list; the typed words are highlighted in the items (shown alone when nothing matches) |
| arrows | previous / next item |
| Tab | completes with the selected item |
| Enter | chooses |
| Shift+Enter | uses the typed text |
| Ctrl+Enter | chooses and keeps the menu open |
| Escape | closes |
| Ctrl+a / Ctrl+e | start / end of the line |
| Ctrl+u / Ctrl+k | delete left / right |
| Ctrl+w | delete a word |
| Ctrl+y | paste |

Dead keys and compose don't work in menus.

### GTK apps

```python
gtk = {
    "theme": "adw-gtk3-dark",
    "icon_theme": "Papirus-Dark",
    "cursor_theme": "Bibata-Modern-Classic",
    "font": "DejaVu Sans 10",
    "dark": True,      # dark mode
    "accent": True,    # apps, folder icons and the cursor use the accent color
}
```

`None` leaves a setting unchanged. Open GTK apps update when you save. pytwm also writes these settings to the GTK settings files and gsettings, for apps started later. libadwaita apps follow only `dark` and the accent.

With `accent`, the cursor has the accent color in place of black, so choose a black cursor theme, like `Bibata-Modern-Classic` (round) or `Bibata-Original-Classic` (sharp). pytwm makes the colored copy in `~/.local/share/icons`. Open apps change cursor when you save.

Old GTK 2 apps get Adwaita's GTK 2 look (package gnome-themes-extra-gtk2) when the theme has no GTK 2 version, like adw-gtk3.

### Compositor

```python
compositor = {
    "vsync": True,          # no tearing
    "fade": 0.1,            # fade time in seconds; 0: none
    "backend": "glx",       # "glx" (graphics card) or "xrender" (CPU)
    "blur": 5,              # blur behind see-through windows, 1-20; needs "glx"
}
```

pytwm runs picom with these settings (the default, in `parts.py`). `compositor = None` turns it off. Use `"xrender"` if `"glx"` doesn't work, e.g. in a virtual machine. A see-through terminal needs the compositor.

### Notifications

Notifications show in the middle of the bar, one at a time. `(+2)` means two more are waiting. Critical ones come first and stay until dismissed. pytwm's own errors show this way too.

```python
notification_timeout = 10    # seconds
```

Clicking a notification runs its default action, e.g. opens the browser tab it came from; it stays on the bar. `notify_next` dismisses it.

`toggle_notifications` (Super+Shift+N, or system menu → Toggle notifications) pauses them: they wait until turned back on. Their sounds are not: the apps play those themselves.

### Screen lock

`lock` locks the screen. Type your password and press Enter; Escape clears the input.

| Setting | What it does |
|---|---|
| `lock_colors` | screen color: `"init"`, `"input"` while typing, `"failed"` after a wrong password |
| `lock_failonclear` | `True` shows `"failed"` when the input is cleared |

### Screen off

`screen_off = 10` turns the screen off after 10 idle minutes. `None` keeps it on.

## Programs

Each program is a command: the program and its options, e.g. `["flameshot", "gui"]`.

| Setting | Used by |
|---|---|
| `terminal` | its key, and `term()` |
| `editor` | its key, and system menu → Configuration files |
| `browser`, `file_manager`, `screenshot` | their keys; `browser` also opens system menu → Printers & scanners → Printers |
| `sound_settings`, `display_settings`, `system_monitor` | system menu |
| `package_manager` | AUR updates in the status |
| `vpn_connect`, `vpn_disconnect` | autostart, and system menu → Network → Toggle VPN |
| `cloud_services` | commands started at login once the network is up, e.g. `[["syncthing"]]` |

`browser = default_browser` opens the system's default browser.

`browser_menu`, on Super+W, opens `browser`; when it has more than one profile, a menu asks which. It knows the profiles of Chromium, Chrome, Brave, Vivaldi, Edge, Helium, Firefox and LibreWolf (`browser_homes` in `parts.py`); other browsers just open.

`not_set_notify("Web browser")` marks a program as not set: using it shows a notification.

## Keys

```python
def keys():
    return {
        "super+w":       ["vivaldi"],            # run a command
        "super+e":       term("helix"),          # run a program in the terminal
        "XF86AudioMute": sh("pactl set-sink-mute @DEFAULT_SINK@ toggle"),   # a shell line
        "super+shift+l": lock,                   # call a function
        "super+Right":   (focusdir, "right"),    # call a function with a value
    }
```

The keys for windows, layouts, workspaces and monitors are in `window_keys()` in `parts.py`. A key in `keys()` replaces one there, and `None` removes it: `"super+q": None`.

Modifiers: `super`, `shift`, `ctrl`, `alt`. Key names are X key names; run `xev -event keyboard` to see them.

Hold Super and, after `key_hints` seconds (0.4), a list of the Super keys shows in the middle of the screen. Hold Shift, Ctrl or Alt as well to see the keys with those; "Shift …" at the bottom says holding Shift shows more. The list closes when you press a key or let go of Super. `key_hints = None` turns it off. While Super is held, every key goes to pytwm, so a Super key that pytwm has no binding for never reaches the windows.

### Functions for keys

| Function | What it does |
|---|---|
| `launcher` | program launcher: the installed apps; anything else typed runs as a command |
| `lock` | lock the screen |
| `(volume, +5)` | volume up 5% (`-5`: down) |
| `mute`, `mic_mute` | mute / unmute sound or microphone |
| `(brightness, +5)` | brightness up 5% (`-5`: down) |
| `notify_next` | dismiss the notification |
| `notify_dismiss_all` | dismiss every notification, the waiting ones too |
| `toggle_notifications` | pause / resume notifications |
| `random_accent` | new random accent color, saved in `pref.py` |
| `reload` | restart pytwm |
| `quit` | quit pytwm and log out |
| `killclient` | close the window |
| `zoom` | swap the window with the master |
| `togglefloating` | float / tile the window |
| `togglebar` | show / hide the bar |
| `(focusdir, "left")` | focus the window to the left (`"right"`, `"up"`, `"down"`) |
| `(swapdir, "left")` | swap the window with the one to the left |
| `(focusstack, +1)` | focus the next window (`-1`: previous) |
| `(incnmaster, +1)` | one more window in the master area (`-1`: fewer) |
| `(setmfact, +0.01)` | wider master area (`-0.01`: narrower) |
| `(setcfact, +0.05)` | taller window (`-0.05`: shorter, `0`: even) |
| `(setlayout, n)` | layout `n` of `layouts()`; `setlayout` alone: previous layout |
| `show_workspace` | the workspaces shown before |
| `(show_workspace, workspace_mask(3))` | show workspace 3 (`ALL_WORKSPACES`: all) |
| `(move_to_workspace, workspace_mask(3))` | move the window to workspace 3 (`ALL_WORKSPACES`: all) |
| `(toggle_workspace, workspace_mask(3))` | show / hide workspace 3 as well as the ones shown |
| `(toggle_on_workspace, workspace_mask(3))` | add / remove the window on workspace 3 as well |
| `(focusmon, +1)` | focus the next monitor (`-1`: previous) |
| `(move_to_monitor, +1)` | move the window to the next monitor (`-1`: previous) |
| `movemouse`, `resizemouse` | move / resize with the mouse |

### Workspace keys

`workspace_keys = "super"` adds keys for workspaces 1 to 9: modifier+n shows workspace n, +shift moves the window there, +ctrl shows / hides workspace n as well, +ctrl+shift adds / removes the window on workspace n as well.

### Mouse buttons

`buttons()` is in `parts.py`; to change it, copy it into `pref.py`:

```python
def buttons():
    return {
        "window: super+button1":  movemouse,
        "workspaces: button1":    show_workspace,
    }
```

Places: `workspaces`, `layout`, `title`, `status`, `window`, `desktop`. Buttons: `button1` left, `button2` middle, `button3` right. On `workspaces`, a function without a value gets the clicked workspace.

## Workspaces and rules

`workspaces` is the list of workspace names; the first 9 get keys.

A workspace works a little differently than in most desktops: a window can be on several workspaces at once (`toggle_on_workspace`), and you can show several at once (`toggle_workspace`), so their windows are tiled together. An older `pref.py` that still says `tags`, `tag_keys`, `hide_vacant_tags`, `"tag"` in rules, or `view`, `tag`, `tagmask` and the other dwm names, keeps working.

`rules` place windows when they open:

```python
rules = {
    "Gimp":                       {"float": True},       # by class
    "Firefox":                    {"workspace": 9},
    "title: Picture-in-Picture":  {"float": True},       # by title
    "instance: scratch":          {"workspace": [1, 2], "monitor": 1},
}
```

A rule matches when the class, title or instance contains the text (case-sensitive). Every matching rule applies. `xprop | grep WM_CLASS` shows a window's instance and class.

## Layouts

| Setting | What it does |
|---|---|
| `mfact` | master area's share of the screen, `0.05` to `0.95` |
| `nmaster` | number of windows in the master area |
| `resizehints` | `True`: tiled windows keep the sizes they ask for |
| `lockfullscreen` | `True`: focus stays on a fullscreen window |
| `layouts()` | the layouts as `(symbol, function)`; the first is the default. The symbols are icons from the Nerd Font (text like `"[]="` works too); in monocle the bar adds the number of windows |

Layout functions: `tile`, `monocle` (one window at a time) and `None` (floating). Each workspace keeps its own layout.

Tiled windows are told they are maximized, so apps that draw their own title bar and shadow (ONLYOFFICE, some GTK and Electron apps) fill their tile. Floating windows keep their own frame.

## Autostart

`autostart()` runs once at login, on `session_display` only (not in Xephyr, not on reload). By default it calls `start_services()` (in `parts.py`: the polkit agent), then starts a terminal and the VPN, and once the VPN is on, `cloud_services`.

## Status

`status()` returns the text on the right of the bar, every `status_interval` seconds. The default shows updates, notifications, volume, CPU, memory, Bluetooth, network, VPN, uptime and time. Updates show only when there are some: the number of package updates, and "pytwm" when GitHub has a newer version (see [Updating](#updating)). `status()` and each part are functions in `parts.py`. The icons in front of each part are in `icons`, also in `parts.py`; change one from `pref.py` with `icons["cpu"] = "..."`. They come from the Nerd Font in `fonts`. Each state has its own icon (`"wifi"`, `"wifi_off"`, `"wifi_alert"`, …). A part you turned off (Wi-Fi off, muted, paused, no VPN) is drawn in the `"dim"` color of `colors`; one that needs you (on but not connected, no connection, battery low) in `alert_color`. In a part of your own, `part("cpu", "5%", state="alert")` does the same. `colored(text, "#rrggbb")` draws any text on the bar in another color.

Without `status()`, the bar shows the root window name (set with `xsetroot -name`).

## Menus

The system menu, `system_menu`, and its submenus are in `parts.py`. Write your own with `choose()` or `menu()`:

```python
def power_menu(arg):
    choose({
        "Lock":    lambda: lock(None),
        "Suspend": lambda: launch(["systemctl", "suspend"]),
    }, prompt="Power:")

# in keys():
"super+p": power_menu,
```

Your functions bound to keys run in the background, so a slow command doesn't freeze the windows. Errors show in the bar.

`config_files` is the list system menu → Configuration files opens.

System menu → Printers & scanners shows only when CUPS is installed (`setup.sh` offers it). Printers opens CUPS in your browser, to add and manage printers; it asks for your login password. Scan opens xsane.

## Watchers

Loops in `parts.py`, started by `watchers()`. pytwm calls it on `session_display` every time it starts, after a reload too, since the loops end with the process it replaces:

- `battery_watch()`: notifies when the charger is plugged in or out, and warns when the battery is at or below `battery_low` percent. Plugging the charger in takes the low-battery and "discharging" notices away; unplugging it takes "charging" away.
- `updates_watch()`: looks for package updates and a newer pytwm every hour, for the status.

## Functions for pref.py

A command is a list (`["prog", "arg"]`) or a shell line (`"prog | prog"`).

| Function | What it does |
|---|---|
| `launch(cmd, workspace=None)` | start a command; with `workspace`, its windows open on that workspace, e.g. `launch(terminal, 2)` |
| `output(cmd, timeout=5)` | run a command and return its output (`""` after the timeout) |
| `sh("cmd")` | a shell line as a command |
| `term("prog")` | a command that runs `prog` in the terminal |
| `notify(text, ms=None, urgency=None)` | show a notification; `urgency`: `"low"`, `"normal"` or `"critical"` |
| `notify_dismiss(text)` | take away the notifications with this text |
| `menu(items, prompt=None, lines=None)` | show a menu; returns the item picked, or `None` |
| `choose({"text": action}, prompt=None)` | show a menu and run the action picked |
| `in_background(func, *args)` | run a function in the background |
| `watch(cmd, func)` | call `func(line)` for each line a command prints; start it with `in_background` |
| `wait_for_network()` | wait until the internet is reachable |
| `wait_for_vpn()` | wait until a VPN is active; notifies once after a minute |
| `every(seconds, func)` | `func()`'s result, recomputed at most every `seconds` |
| `update_status()` | update the status now |
| `wm(func, value)` | call a window function from a menu, e.g. `wm(show_workspace, workspace_mask(3))` |
| `lock(None)` | lock the screen |
| `pause_notifications(True)` | pause notifications (`False`: resume) |
| `notifications_paused()` | `True` while paused |
| `workspace_mask(1, 2)` | the workspaces with these numbers |
| `not_set_notify("name")` | a placeholder for a program not set |

`launch(cmd, workspace)` doesn't place windows of a program that hands them to a copy already running, e.g. a second browser window.

## What happens when you save

1. pytwm checks that the files compile. If not, nothing changes and the error shows in the bar.
2. Otherwise it restarts with the new code. Windows don't move.
3. If the new version fails to start, pytwm goes back to the previous one and shows the error.

If a file is broken at login, pytwm exits. Test big changes in Xephyr first. `autoreload = False` turns off restarting on save.

## Testing in a window

With `xorg-server-xephyr` installed:

```sh
Xephyr :5 -screen 1280x720 -ac &
DISPLAY=:5 ~/.local/share/pytwm/venv/bin/python ~/.config/pytwm/pytwm.py &
```

Press Ctrl+Shift in the Xephyr window to send your keys to it; again to release them.

## How it runs

- `~/.xinitrc` starts pytwm. Errors go to `~/.local/state/pytwm/pytwm.log` (previous session: `pytwm.log.old`).
- `pytwm.py keys` prints your keys in a terminal; `--watch` reprints them when you save.
- Images open in nsxiv, web pages in Helium. Removable drives are mounted by udiskie.
- Saved passwords are kept in gnome-keyring, unlocked at login. Electron apps use it through `~/.config/electron-flags.conf`.
- Bash gets its prompt, history search (Up/Down), Alt+Left/Right and `calc` from `~/.config/pytwm/bashrc_extras`. `~/.bashrc` stays yours; `setup.sh` only adds the line that reads that file.
- After adding a Python package: `~/.local/share/pytwm/venv/bin/pip freeze > ~/.config/pytwm/requirements.txt`.

## Updating

When there is a newer version of pytwm on GitHub, the status shows "pytwm" with a refresh icon. To update, get it into the copy of the repository you installed from and run `setup.sh` again:

```sh
cd pytwm
git pull
bash setup.sh
```

It first asks which steps to run (packages, file manager, printing, pytwm, system settings, defaults), all ticked; to update only pytwm's files and Python packages, keep just "pytwm". The first run, before `dialog` is installed, runs them all.

`setup.sh` replaces all files except `pref.py`: if yours differs, it offers to show the differences and asks which to keep.

`setup.sh` saves the date of the commit it installed in `~/.local/state/pytwm/installed`; the check compares it with the latest commit on GitHub. Your own commits don't count as updates, pushed or not. Without that file (pytwm not installed by `setup.sh` from a git clone) there is no check.
