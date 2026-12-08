"""
pytwm parts: the status bar, the menus, the layouts and the watchers. It is
loaded just before pref.py, into the same namespace, so pref.py can use
everything here and these functions see pref.py's settings (terminal,
vpn_connect, battery_low, ...). Anything of the same name in pref.py replaces
the one here: copy status() or system_menu() there to change it, or change
one icon with icons["cpu"] = "...". Saving this file applies it, like pref.py.

Everything pytwm offers is described in doc.md, next to this file.
"""

import configparser
import json
import os
import shutil
import time

# ============================================================================
#  Settings
#  Ones that rarely change. Set any of them in pref.py to change it.
# ============================================================================

snap = 32                     # snap pixel (move/resize with the mouse)
resizehints = True    # True means respect size hints in tiled resizals
lockfullscreen = True # True will force focus on the fullscreen window
menu_case_insensitive = True
menu_worddelimiters = " "    # characters that separate words for Ctrl+w
lock_failonclear = True      # show "failed" when the input is cleared
session_display = ":0"        # the display your session runs on (see: echo $DISPLAY)
autoreload = True     # restart in place when pytwm.py, pref.py or parts.py is saved
menu_topbar = True           # False puts the wide menu at the bottom
menu_prompt = "Exec:"        # prompt for the launcher; None for none
notification_timeout = 10    # seconds on the bar; critical ones stay until clicked
battery_low = 10             # percent: battery_watch warns at or below this, unplugged
mfact = 0.55                 # master area's share of the screen [0.05..0.95]
nmaster = 1                  # number of windows in the master area

borderpx = 3                 # border of windows, in pixels
gaps = 6                     # pixels between windows and around the screen edge; 0: none
showbar = True               # False means no bar
topbar = True                # False means bottom bar
bar_title = False            # True shows the focused window's title in the bar
hide_vacant_workspaces = True   # show only workspaces with windows, and the one you're on
menu_lines = 0               # 0: one horizontal line; N: vertical list of N items
menu_wide = False            # False: on the bar, where notifications show; True: across the screen
key_hints = 0.4              # seconds Super is held before a list of its keys shows; None: never

# Compositor (picom): smooth drawing (vsync) and fades. None turns it off.
compositor = {
    "vsync": True,                   # no tearing when scrolling or watching video
    "fade": 0.1,                     # seconds windows take to fade in and out; 0 = no fading
    "backend": "glx",                # "glx" (graphics card) or "xrender" (CPU, e.g. in a virtual machine)
    "blur": 5,                       # blur behind see-through windows, 1-20 (needs "glx"); 0 = none
}

# The browser set as the system's default, asked each time it starts.
default_browser = ["sh", "-c", 'gtk-launch "$(xdg-settings get default-web-browser)" "$@"', "sh"]

# pytwm's own monitor settings, next to this file; it runs in a terminal: term(monitors_sh)
monitors_sh = os.path.join(os.path.dirname(pytwm_file), "monitors.sh")

# Functions, so they take the colors set in pref.py.
def colors():
    return {
        #          fg           bg          border
        "norm":   (text,        background, border),      # unselected workspaces, menu items, borders
        "sel":    (text_active, accent,     accent),      # selected workspace and item, focused window
        "urgent": (text_active, "#990000",  "#990000"),   # critical notifications
        "dim":    (mix_color(text, background, 0.45), background, border),   # empty workspaces
    }

def lock_colors():
    return {
        "init":   "black",       # after locking
        "input":  accent,        # while typing the password
        "failed": "#CC3333",     # after a wrong password
    }

# Keys for windows, layouts, workspaces and monitors; keys() in pref.py adds to these.
def window_keys():
    return {
        # --- windows -------------------------------------------------------
        "super+Right":           (focusdir, "right"),    # focus the window to the right
        "super+Left":            (focusdir, "left"),
        "super+Down":            (focusdir, "down"),
        "super+Up":              (focusdir, "up"),
        "super+ctrl+Right":      (swapdir, "right"),     # move the window right (swap)
        "super+ctrl+Left":       (swapdir, "left"),
        "super+ctrl+Down":       (swapdir, "down"),
        "super+ctrl+Up":         (swapdir, "up"),
        "super+Return":          zoom,                   # swap with the master window
        "super+q":               killclient,             # close the window
        "super+shift+space":     togglefloating,         # float / tile the window
        "super+shift+i":         (incnmaster, +1),       # one more window in the master area
        "super+shift+d":         (incnmaster, -1),       # one less
        "super+shift+Right":     (setmfact, +0.01),      # wider master area
        "super+shift+Left":      (setmfact, -0.01),      # narrower
        "super+shift+Up":        (setcfact, +0.05),      # taller window, in its column
        "super+shift+Down":      (setcfact, -0.05),      # shorter
        "super+shift+t":         (setlayout, 0),         # tiled      (layouts() below)
        "super+shift+f":         (setlayout, 1),         # floating
        "super+shift+m":         (setlayout, 2),         # monocle: one window at a time
        "super+b":               togglebar,              # show / hide the bar

        # --- workspaces and monitors ---------------------------------------
        "super+Tab":             show_workspace,         # back to the workspaces shown before
        "super+0":               (show_workspace, ALL_WORKSPACES),     # show all workspaces
        "super+shift+0":         (move_to_workspace, ALL_WORKSPACES),  # put the window on all
        "super+comma":           (focusmon, -1),         # focus the previous monitor
        "super+period":          (focusmon, +1),
        "super+shift+comma":     (move_to_monitor, -1),  # move the window to the previous monitor
        "super+shift+period":    (move_to_monitor, +1),
    }

# workspace_keys+1..9 show workspaces, +shift moves the window there,
# +ctrl / +ctrl+shift show one as well / put the window on one as well
workspace_keys = "super"

# Mouse buttons: "place: keys+button" (places: workspaces, layout, title, status, window, desktop)
def buttons():   # a function, so it sees terminal and the rest of pref.py
    return {
        "layout: button1":        setlayout,                 # back to the last layout
        "layout: button3":        (setlayout, 2),
        "title: button2":         zoom,
        "status: button2":        terminal,
        "window: super+button1":  movemouse,                 # drag to move
        "window: super+button2":  togglefloating,
        "window: super+button3":  resizemouse,               # drag to resize
    }


# ============================================================================
#  Status
#  status() returns the text on the right of the bar.
# ============================================================================

status_interval = 1           # seconds

# Icons from the Nerd Font in fonts, all from its Material Design set (nf-md-*) so they
# look alike; https://www.nerdfonts.com/cheat-sheet has more.
icons = {
    "sound": "\U000f057e",      # volume
    "sound_off": "\U000f075f",  # muted
    "cpu": "\U000f035b",        # chip
    "ram": "\U000f01bc",        # database
    "battery": "\U000f0079",
    "charging": "\U000f0084",   # battery with a plug
    "bluetooth": "\U000f00af",
    "bluetooth_connected": "\U000f00b1",
    "bluetooth_off": "\U000f00b2",
    "ethernet": "\U000f0200",
    "ethernet_off": "\U000f0319",   # cables with an x: no connection at all
    "network_off": "\U000f001d",    # airplane: networking turned off
    "wifi": "\U000f05a9",
    "wifi_alert": "\U000f16b5",     # on, but not connected
    "wifi_off": "\U000f05aa",       # turned off
    "vpn": "\U000f0498",        # shield
    "vpn_off": "\U000f099e",
    "uptime": "\U000f0150",     # clock
    "date": "\U000f00ed",       # calendar
    "notifications": "\U000f009a",  # bell
    "notifications_off": "\U000f009b",  # paused
    "updates": "\U000f03d5",    # package with an arrow up
    "pytwm_updates": "\U000f0450",  # refresh
}
# A part is drawn in the text color when on, in colors()'s "dim" when you turned
# it off (Wi-Fi off, muted, paused), and in alert_color when it needs you (no
# connection, battery low).
alert_color = "#ff5555"

def status():
    parts = [system_updates_status(), pytwm_updates_status(), notifications_status(), sound_status(), cpu_status(), ram_status()]
    if battery():                                   # laptops only
        parts.append(battery_status())
    if has_bluetooth():
        parts.append(every(5, bluetooth_status))
    parts += [every(5, network_status), every(5, vpn_status), every(30, uptime_status), part("date", time.strftime("%H:%M, %a, %b %d "))]
    return " " + "  ".join(p for p in parts if p)   # the update parts are empty when there are none


def plain(cmd, timeout=5):
    """output(), with the program's messages untranslated (English), so they
    can be read the same way in any language."""
    if isinstance(cmd, str):
        return output("LC_ALL=C.UTF-8 " + cmd, timeout)
    return output(["env", "LC_ALL=C.UTF-8", *cmd], timeout)


def part(icon, text="", state="on", on=True):
    """A part of the status: the icon named icon in icons, then text. state:
    "on", "off" (turned off by you: dim) or "alert" (needs you: alert_color).
    on=False is the older way to say "off"."""
    s = icons[icon] + (" " + text if text else "")
    if isinstance(state, bool):            # part(icon, text, False), as before
        state, on = "on", state
    if state == "on" and not on:
        state = "off"
    if state == "off":
        dim = colors.get("dim", (mix_color(colors["norm"][0], colors["norm"][1], 0.45),))[0]
        return colored(s, dim)
    if state == "alert":
        return colored(s, alert_color)
    return s


_sound = {"text": None, "watching": False}

def sound_status():
    """The volume ("30%"), or the muted icon, dim. pactl is asked
    only after sound_changed() reports a change (volume keys, pulsemixer,
    headphones), not every second."""
    if not _sound["watching"]:
        _sound["watching"] = True
        in_background(watch, ["pactl", "subscribe"], sound_changed)
    if _sound["text"] is None:
        if plain("pactl get-sink-mute @DEFAULT_SINK@").split()[1:2] == ["yes"]:
            _sound["text"] = part("sound_off", state="off")
        else:
            levels = [w for w in plain("pactl get-sink-volume @DEFAULT_SINK@").split() if w.endswith("%")]
            _sound["text"] = part("sound", levels[0] if levels else "")
    return _sound["text"]


def sound_changed(line):
    if " on sink #" in line or " on server" in line:    # the output, or which one is used
        _sound["text"] = None
        update_status()


_cpu_last = [0, 0]

def cpu_status():
    """CPU use since the last call, from /proc/stat."""
    with open("/proc/stat") as f:
        v = [int(x) for x in f.readline().split()[1:]]
    idle, total = v[3] + v[4], sum(v[:8])
    dt, di = total - _cpu_last[0], idle - _cpu_last[1]
    _cpu_last[:] = [total, idle]
    return part("cpu", "%d%%" % (100 * (dt - di) // dt if dt else 0))


def ram_status():
    """Memory in use, from /proc/meminfo (like free: total minus available)."""
    m = {}
    with open("/proc/meminfo") as f:
        for line in f:
            k, v = line.split(":", 1)
            m[k] = int(v.split()[0])
    return part("ram", "%d%%" % ((m["MemTotal"] - m["MemAvailable"]) * 100 // m["MemTotal"]))


def battery_status():
    """The battery's charge, with a plug icon while it charges; in alert_color
    at or below battery_low, unplugged."""
    bat = battery()
    charging = battery_read(bat, "status") == "Charging"
    capacity = battery_read(bat, "capacity")
    low = not charging and capacity.isdigit() and int(capacity) <= battery_low
    return part("charging" if charging else "battery", capacity + "%", "alert" if low else "on")


def has_bluetooth():
    """True when the machine has a Bluetooth adapter."""
    return os.path.isdir("/sys/class/bluetooth") and bool(os.listdir("/sys/class/bluetooth"))


def bluetooth_on():
    return "Powered: yes" in plain("bluetoothctl show")


def bluetooth_status():
    """The connected device's name; the plain icon when nothing is connected,
    and the crossed one, dim, when Bluetooth is off."""
    if not bluetooth_on():
        return part("bluetooth_off", state="off")
    names = [l.split(" ", 2)[2] for l in plain("bluetoothctl devices Connected").splitlines()
             if l.startswith("Device ") and l.count(" ") >= 2]
    return part("bluetooth_connected", names[0]) if names else part("bluetooth")


def ip_address(dev):
    for l in plain(["ip", "-4", "address", "show", "dev", dev]).splitlines():
        if "inet " in l and "127.0.0.1" not in l:
            return l.split()[1].split("/")[0]
    return ""


def nmcli_rows(fields, *args, timeout=5):
    """nmcli's script-friendly output (-t) as rows of fields: nmcli_rows("TYPE,DEVICE",
    "connection", "show", "--active") -> [["802-3-ethernet", "eno1"], ...]"""
    rows = []
    for line in plain(["nmcli", "-t", "-f", fields, *args], timeout).splitlines():
        cells = line.replace("\\:", "\0").split(":")       # "\:" is a ":" inside a value
        rows.append([c.replace("\0", ":") for c in cells])
    return rows


def network_status():
    """The cable or Wi-Fi icon, with details when connected. When not: an
    airplane, dim, with networking off; Wi-Fi crossed, dim, with Wi-Fi off;
    Wi-Fi with "!" in alert_color when it is on but not connected; cables with
    an x in alert_color without Wi-Fi."""
    active = nmcli_rows("TYPE,DEVICE", "connection", "show", "--active")
    eth = [dev for kind, dev in active if kind == "802-3-ethernet"]
    if eth:
        return part("ethernet", ip_address(eth[0]))
    wifi = [dev for kind, dev in active if kind == "802-11-wireless"]
    if wifi:
        # --rescan no: only what NetworkManager already knows, no new scan
        used = [r for r in nmcli_rows("IN-USE,SIGNAL,SSID", "device", "wifi", "list", "--rescan", "no")
                if r[0] == "*"]
        signal, ssid = used[0][1:3] if used else ("", "")
        return part("wifi", "%s%% %s %s" % (signal, ssid, ip_address(wifi[0])))
    if plain("nmcli networking").strip() == "disabled":
        return part("network_off", state="off")
    if wifi_device():
        if plain("nmcli radio wifi").strip() == "disabled":
            return part("wifi_off", state="off")
        return part("wifi_alert", state="alert")
    return part("ethernet_off", state="alert")


def vpn_names():
    """The active VPN connections' names in NetworkManager (any VPN it runs:
    OpenVPN, WireGuard, Proton, ...)."""
    return [name for name, kind in nmcli_rows("NAME,TYPE", "connection", "show", "--active")
            if kind.startswith(("tun", "wireguard", "vpn"))]


def vpn_active():
    return bool(vpn_names())


def vpn_status():
    """The VPN's name without a leading "...VPN" word ("ProtonVPN PT#79" -> "PT#79");
    the crossed shield, dim, when there is none."""
    names = vpn_names()
    if not names:
        return part("vpn_off", state="off")
    words = names[0].split()
    if len(words) > 1 and "vpn" in words[0].lower():
        words = words[1:]
    return part("vpn", " ".join(words))


def uptime_status():
    """How long the computer has been on: "5h 07m"."""
    with open("/proc/uptime") as f:
        minutes = int(float(f.read().split()[0])) // 60
    return part("uptime", "%dh %02dm" % divmod(minutes, 60))


def system_updates_status():
    """The number of package updates; nothing when there are none."""
    n = len(_updates["packages"])
    return part("updates", str(n)) if n else ""


def pytwm_updates_status():
    """"pytwm" when GitHub has a newer version; nothing otherwise."""
    return part("pytwm_updates", "pytwm") if _updates["pytwm"] else ""


def notifications_status():
    if notifications_paused():
        return part("notifications_off", state="off")
    return part("notifications")


# ============================================================================
#  Menus
#  The system menu and its submenus.
# ============================================================================

HOME = os.path.expanduser("~")
doc_file = os.path.join(os.path.dirname(pytwm_file), "doc.md")
doc_css = os.path.join(os.path.dirname(pytwm_file), "doc.css")
doc_page = HOME + "/.cache/pytwm/doc.html"


def help_open():
    """Opens doc.md in the browser, as a web page styled by doc.css in pytwm's
    colors and fonts. The page is made again when doc.md, doc.css or pref.py
    has changed since. Your keys, as they are set now, go where doc.md says
    <!-- keys -->."""
    sources = (doc_file, doc_css, prefs_file, parts_file)
    try:
        if not os.path.exists(doc_page) or os.path.getmtime(doc_page) < max(map(os.path.getmtime, sources)):
            import markdown
            with open(doc_file, encoding="utf-8") as f:
                body = markdown.markdown(f.read(), extensions=["tables", "fenced_code", "toc"])
            body = body.replace("<table>", '<div class="wrap"><table>').replace("</table>", "</table></div>")
            body = body.replace("<!-- keys -->", keys_html())
            with open(doc_css, encoding="utf-8") as f:
                css = f.read()
            ui_font = gtk.get("font", "sans-serif").rsplit(" ", 1)[0]   # "DejaVu Sans 10": the family
            mono_font = fonts[0].split(":")[0]
            theme = (":root { --background: %s; --text: %s; --text-active: %s; --border: %s; "
                     "--accent: %s; --font: \"%s\"; --mono: \"%s\"; color-scheme: dark; }\n"
                     % (background, text, text_active, border, accent, ui_font, mono_font))
            os.makedirs(os.path.dirname(doc_page), exist_ok=True)
            with open(doc_page, "w", encoding="utf-8") as f:
                f.write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                        "<title>pytwm help</title>\n<style>\n%s%s</style>\n</head>\n"
                        "<body>\n<main>\n%s\n</main>\n</body>\n</html>\n" % (theme, css, body))
    except ImportError:
        notify("Help needs the markdown package: run setup.sh")
        return
    launch([*browser, doc_page])

# Browsers whose profiles browser_menu() reads, by .desktop name or program:
# (the program, where it keeps its profiles). Chromium's kind keep them in
# "Local State", Firefox's in profiles.ini.
browser_homes = {
    "chromium":              ("chromium", "~/.config/chromium"),
    "google-chrome":         ("google-chrome-stable", "~/.config/google-chrome"),
    "google-chrome-stable":  ("google-chrome-stable", "~/.config/google-chrome"),
    "brave-browser":         ("brave", "~/.config/BraveSoftware/Brave-Browser"),
    "brave":                 ("brave", "~/.config/BraveSoftware/Brave-Browser"),
    "vivaldi-stable":        ("vivaldi-stable", "~/.config/vivaldi"),
    "vivaldi":               ("vivaldi", "~/.config/vivaldi"),
    "microsoft-edge":        ("microsoft-edge-stable", "~/.config/microsoft-edge"),
    "microsoft-edge-stable": ("microsoft-edge-stable", "~/.config/microsoft-edge"),
    "helium":                ("helium-browser", "~/.config/net.imput.helium"),
    "helium-browser":        ("helium-browser", "~/.config/net.imput.helium"),
    "firefox":               ("firefox", "~/.config/mozilla/firefox ~/.mozilla/firefox"),
    "librewolf":             ("librewolf", "~/.config/librewolf/librewolf ~/.librewolf"),
}


def browser_profiles():
    """The profiles of `browser` (the system's default one with default_browser),
    as [(name, command that opens it)]; [] for a browser not in browser_homes."""
    if callable(browser):                       # a not_set_notify placeholder
        return []
    if browser is default_browser:
        name = plain("xdg-settings get default-web-browser").strip().removesuffix(".desktop")
    else:
        name = os.path.basename(browser[0])
    if name not in browser_homes:
        return []
    program, homes = browser_homes[name]
    cmd = [program] if browser is default_browser else list(browser)
    for home in map(os.path.expanduser, homes.split()):
        if os.path.exists(os.path.join(home, "Local State")):          # Chromium's kind
            try:
                with open(os.path.join(home, "Local State"), encoding="utf-8") as f:
                    info = json.load(f)["profile"]
                found = info["info_cache"]
            except (OSError, ValueError, KeyError, TypeError):
                return []
            order = [d for d in info.get("profiles_order", []) if d in found]
            order += sorted(d for d in found if d not in order)
            return [(found[d].get("name") or d, cmd + ["--profile-directory=" + d]) for d in order]
        if os.path.exists(os.path.join(home, "profiles.ini")):        # Firefox's kind
            ini = configparser.ConfigParser(interpolation=None)
            try:
                ini.read(os.path.join(home, "profiles.ini"), encoding="utf-8")
            except configparser.Error:
                return []
            return [(ini[s]["Name"], cmd + ["-P", ini[s]["Name"]])
                    for s in ini.sections() if s.startswith("Profile") and "Name" in ini[s]]
    return []


def browser_menu(arg=None):
    """The browser; when it has more than one profile, a menu asks which."""
    profiles = browser_profiles()
    if len(profiles) < 2:
        return launch(browser)
    commands = dict(profiles)
    picked = menu(list(commands), prompt="Browser profile:")
    if picked in commands:
        launch(commands[picked])

config_files = [
    prefs_file, HOME + "/.bashrc",
    HOME + "/.config/helix/config.toml",
    HOME + "/.config/alacritty/alacritty.toml",
]


def system_menu(arg):
    choose({
        "Network":              network_menu,
        "Sound":                lambda: launch(sound_settings),
        "Display":              lambda: launch(display_settings),
        "Toggle notifications": toggle_notifications,     # pause / resume them
        "System monitor":       lambda: launch(system_monitor),
        "Search files":         search_menu,
        "Printers & scanners":  printers_menu if shutil.which("lpstat") else None,   # CUPS installed
        "Configuration files":  lambda: launch(term(*editor, *config_files)),
        "Help":                 lambda: in_background(help_open),
        "Exit":                 exit_menu,
    }, prompt="System:")


def exit_menu():
    choose({
        "Lock":     lambda: lock(None),
        "Log out":  lambda: wm(quit),         # pytwm ends, so X ends and you're logged out
        "Reboot":   lambda: launch(["reboot"]),
        "Shutdown": lambda: launch(["shutdown", "now"]),
    }, prompt="Exit:")


def toggle_notifications(arg=None):
    if notifications_paused():
        pause_notifications(False)
        notify("Notifications on")
    else:
        notify("Notifications off", 1000)
        time.sleep(1)
        pause_notifications(True)


def wifi_device():
    """The Wi-Fi device (e.g. "wlan0"), or None when the machine has none."""
    return next((dev for dev, kind in nmcli_rows("DEVICE,TYPE", "device") if kind == "wifi"), None)


def network_menu():
    wifi = wifi_device()            # the Wi-Fi entries only when there is Wi-Fi
    choose({
        "List networks":              wifi_menu if wifi else None,
        "Connect/Disconnect network": (lambda: toggle_wifi_connection(wifi)) if wifi else None,
        "Enable/Disable wifi":        toggle_wifi if wifi else None,
        "Enable/Disable Networking":  toggle_networking,
        "Toggle VPN":                 toggle_vpn,
        "Bluetooth":                  bluetooth_menu if has_bluetooth() else None,
    }, prompt="Network:")


def network_action(cmd, failed, timeout=30):
    """Run a network command (Wi-Fi, VPN, Bluetooth). The bar shows what it
    did, so there is no notification when it works; when it doesn't, failed
    is shown as one."""
    if callable(cmd):                   # a not_set_notify placeholder: it says so
        cmd()
        return
    if not run_ok(list(cmd) if isinstance(cmd, (list, tuple)) else sh(cmd), timeout):
        notify(failed)
    refresh_network()


def refresh_network():
    """Shows the network, VPN and Bluetooth parts as they are now, not up to
    5 seconds later; and again a little after, for changes that take a moment
    (an address, a VPN's name)."""
    for again in (False, True):
        if again:
            time.sleep(3)
        for func in (network_status, vpn_status, bluetooth_status):
            every_last.pop(func, None)
        update_status()


def toggle_wifi_connection(dev):
    state = dict(nmcli_rows("DEVICE,STATE", "device")).get(dev, "")
    if state == "connected":
        network_action(["nmcli", "device", "disconnect", dev], "Wi-Fi: could not disconnect")
    else:
        network_action(["nmcli", "device", "connect", dev], "Wi-Fi: could not connect")


def toggle_wifi():
    on = plain("nmcli radio wifi").strip() == "enabled"
    network_action(["nmcli", "radio", "wifi", "off" if on else "on"],
                   "Wi-Fi: could not turn it %s" % ("off" if on else "on"))


def toggle_networking():
    on = plain("nmcli networking").strip() == "enabled"
    network_action(["nmcli", "networking", "off" if on else "on"],
                   "Could not turn networking %s" % ("off" if on else "on"))


def wifi_menu():
    """The networks in range, each once, strongest first."""
    # nmcli scans again when its last scan is 30 s old, which can take over 5 s
    rows = nmcli_rows("SIGNAL,SSID", "device", "wifi", "list", timeout=20)
    ssids = []
    for signal, ssid in sorted(rows, key=lambda r: -int(r[0]) if r[0].isdigit() else 0):
        if ssid and ssid not in ssids:
            ssids.append(ssid)
    ssid = menu(ssids, prompt="Networks:")
    if ssid:
        launch(term("nmcli", "device", "wifi", "connect", ssid, "--ask"))


def bluetooth_menu():
    devices = [l.split(" ", 1)[1] for l in plain("bluetoothctl devices").splitlines()
               if l.startswith("Device ")]
    choice = menu(devices + ["bluetoothctl", "Toggle"], prompt="Bluetooth:")
    if choice == "bluetoothctl":
        launch(term("bluetoothctl"))
    elif choice == "Toggle":
        # bluetoothctl says whether it worked, but exits with 0 either way
        on = bluetooth_on()
        if "succeeded" not in plain(["bluetoothctl", "power", "off" if on else "on"]):
            notify("Bluetooth: could not turn it %s" % ("off" if on else "on"))
        refresh_network()
    elif choice:
        mac, _, name = choice.partition(" ")
        if "Connection successful" not in plain(["bluetoothctl", "connect", mac], timeout=20):
            notify("Could not connect to " + name)
        refresh_network()


def toggle_vpn():
    if vpn_active():
        network_action(vpn_disconnect, "VPN: could not disconnect", timeout=60)
    else:
        network_action(vpn_connect, "VPN: could not connect", timeout=60)


def printers_menu():
    choose({
        "Printers": open_cups,
        "Scan":     (lambda: launch(["xsane"])) if shutil.which("xsane") else None,
    }, prompt="Printers & scanners:")


def open_cups():
    """CUPS's page, in your browser: add and manage printers there."""
    url = "http://localhost:631"
    if callable(browser):           # not set yet: it says so
        browser()
    else:
        launch([*browser, url])


def search_menu():
    """Every file in your home, as a path from there; hidden folders are skipped."""
    files = []
    for folder, subfolders, names in os.walk(HOME):
        subfolders[:] = sorted(s for s in subfolders if not s.startswith("."))
        rel = os.path.relpath(folder, HOME)
        files += [os.path.normpath(os.path.join(rel, n)) for n in sorted(names)]
    chosen = menu(files, prompt="Search ~:")
    if chosen and os.path.exists(os.path.join(HOME, chosen)):
        launch(["xdg-open", os.path.join(HOME, chosen)])


# ============================================================================
#  Layouts
#  The layouts as (symbol, function); mfact and nmaster are in pref.py.
# ============================================================================

def layouts():
    """Index 0 is the default. A layout of None means floating."""
    return [
        # symbol on the bar (Nerd Font icons; text like "[]=" works too), arrange function
        ("\U000f056e",   tile),       # view-dashboard: the master area and the stack
        ("\U000f05b2",   None),       # window-restore: windows over each other (floating)
        ("\U000f05af",   monocle),    # window-maximize: one window; the bar adds how many
    ]


# ============================================================================
#  Watchers
#  Loops that send a notification when something happens.
# ============================================================================

def start_services():
    """Started by autostart() in pref.py: the polkit agent (it asks for your
    password for admin tasks). It keeps running when pytwm reloads."""
    launch(["/usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1"])


def watchers():
    """Started by pytwm on session_display every time it starts, a reload
    too: they are threads of pytwm, so they end when it replaces itself."""
    in_background(battery_watch)
    in_background(updates_watch)


power_supply = "/sys/class/power_supply"


def battery():
    """The battery's folder, or None on a machine without one."""
    if os.path.isdir(power_supply):
        for name in sorted(os.listdir(power_supply)):
            if name.startswith("BAT"):
                return os.path.join(power_supply, name)
    return None


def battery_read(bat, what):
    with open(os.path.join(bat, what)) as f:
        return f.read().strip()


_battery = {"path": None, "status": None}

def battery_watch():
    """Says when the charger is plugged in or out (Linux reports it, through
    udevadm monitor) and warns about a low battery (checked every minute)."""
    bat = _battery["path"] = battery()
    if not bat:
        return
    _battery["status"] = battery_read(bat, "status")
    in_background(battery_low_watch, bat)
    watch(["udevadm", "monitor", "--udev", "--subsystem-match=power_supply"], battery_changed)


def battery_changed(line):
    if "(power_supply)" not in line:     # udevadm's first lines are just a heading
        return
    battery_status_check()
    time.sleep(2)                   # some batteries report their new status a moment later
    battery_status_check()


def battery_status_check():
    status = battery_read(_battery["path"], "status")
    # each takes away the notices that no longer apply, shown or waiting
    if status == "Discharging" and _battery["status"] != "Discharging":
        notify_dismiss("Battery charging")
        notify("Battery discharging")
    elif status == "Charging" and _battery["status"] != "Charging":
        notify_dismiss("Battery low!")
        notify_dismiss("Battery discharging")
        notify("Battery charging")
    _battery["status"] = status


def battery_low_watch(bat):
    while True:
        on_battery = battery_read(bat, "status").lower() in ("discharging", "not charging")
        if on_battery and int(battery_read(bat, "capacity")) <= battery_low:
            notify("Battery low!", urgency="critical")
        time.sleep(60)


_updates = {"packages": [], "pytwm": False}

def updates_watch():
    """Once the network is up, and then every hour, looks for package updates
    and a newer pytwm on GitHub; system_updates_status() and
    pytwm_updates_status() show them. In between, every minute, it drops what
    has been installed since, so the icons go away soon after updating."""
    checked = None
    every = 3600
    latest = None
    while True:
        if checked is None or time.monotonic() - checked >= every:
            wait_for_network()
            packages = package_updates()
            if packages is not None:
                _updates["packages"] = packages
            every = 3600 if packages is not None else 300   # failed (e.g. DNS not up yet at login): retry soon
            latest = pytwm_latest() or latest
            checked = time.monotonic()
        else:
            _updates["packages"] = still_outdated(_updates["packages"])
        installed = pytwm_installed()
        _updates["pytwm"] = bool(latest and installed and latest > installed)
        time.sleep(60)


def package_updates():
    """[(name, new version)] for the packages with updates: checkupdates for the
    repositories (it syncs a temporary copy of the package lists, not the
    system's) and package_manager -Qua for the AUR. None when checkupdates
    failed (it exits 0 with updates, 2 with none, 1 when it couldn't sync), so
    a failed check isn't taken for "no repository updates"."""
    repo = output('checkupdates; echo "$?"', 120).splitlines()
    if not repo or repo[-1] not in ("0", "2"):
        return None
    lines = repo[:-1] + output([*package_manager, "-Qua"], 120).splitlines()
    return [(w[0], w[3]) for w in (line.split() for line in lines) if len(w) >= 4 and w[2] == "->"]


def still_outdated(packages):
    """The packages whose installed version is not yet the new one."""
    if not packages:
        return []
    installed = dict(line.split()[:2] for line in
                     output(["pacman", "-Q", *[name for name, _ in packages]]).splitlines())
    return [(name, new) for name, new in packages if name in installed and installed[name] != new]


def pytwm_installed():
    """The date of the pytwm commit setup.sh installed; None if not installed
    by setup.sh from a git clone."""
    from datetime import datetime
    try:
        with open(os.path.expanduser("~/.local/state/pytwm/installed")) as f:
            return datetime.fromisoformat(f.read().strip())
    except (OSError, ValueError):
        return None


def pytwm_latest():
    """The date of the newest pytwm commit on GitHub; None if GitHub can't be asked."""
    from datetime import datetime
    reply = output(["curl", "-sf", "https://api.github.com/repos/davidnsousa/pytwm/commits/main"], 15)
    try:
        return datetime.fromisoformat(json.loads(reply)["commit"]["committer"]["date"])
    except (ValueError, KeyError, TypeError):   # no answer, or GitHub refused
        return None


def wait_for_network():
    """Waits until NetworkManager says the internet is reachable: "full" after its
    own check, or just "connected" when that check is turned off ("unknown")."""
    while not any(conn == "full" or (state == "connected" and conn == "unknown")
                  for state, conn in nmcli_rows("STATE,CONNECTIVITY", "general")):
        time.sleep(5)


def wait_for_vpn(notice_after=60):
    """Waits until a VPN is active. Notifies once if it takes longer than
    notice_after seconds, so you know why those apps have not opened."""
    waited = 0
    while not vpn_active():
        if waited == notice_after:
            notify("No VPN yet: the apps that need it start once it's on")
        time.sleep(5)
        waited += 5
