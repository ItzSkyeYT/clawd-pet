"""
What Clawd needs to know about a Windows desktop: the windows he can stand on,
the desktop icons, the wallpaper, the pointer's size, and shortcuts.

Plain ctypes, no Qt and no extra packages. Everything here speaks physical
pixels (the pet converts to Qt's scaled ones with to_logical()); the parts that
only decide things are pure functions, so they can be tested anywhere.
"""

import ctypes
import os
import subprocess
import sys
import time
import uuid
from ctypes import wintypes

WINDOWS = sys.platform == "win32"
if WINDOWS:
    import winreg

# ── Windows he can stand on ─────────────────────────────────────────

GWL_STYLE, GWL_EXSTYLE = -16, -20
WS_CAPTION = 0x00C00000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_APPWINDOW = 0x00040000
WS_EX_NOACTIVATE = 0x08000000
DWMWA_EXTENDED_FRAME_BOUNDS, DWMWA_CLOAKED = 9, 14
MONITOR_DEFAULTTONEAREST = 2
SHELL_CLASSES = {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd"}
MIN_SIZE = (80, 40)  # smaller than this is no window to stand on


def window_row(info, stack, own_pid):
    """One window as [x, y, w, h, stacking, fullscreen, active, "", id] in
    physical pixels, or None if he can't stand on it (hidden, minimised, an
    overlay, part of the shell, his own). `info` is what Desktop.info() reads."""
    if (
        not info["visible"]
        or info["iconic"]
        or info["cloaked"]
        or info["pid"] == own_pid
    ):
        return None
    ex = info["exstyle"]
    if info["class"] in SHELL_CLASSES or ex & (WS_EX_TOOLWINDOW | WS_EX_TRANSPARENT):
        return None
    if ex & WS_EX_NOACTIVATE and not ex & WS_EX_APPWINDOW:
        return None
    if not info["titled"] and not ex & WS_EX_APPWINDOW:
        return None
    left, top, right, bottom = info["rect"]
    w, h = right - left, bottom - top
    if w < MIN_SIZE[0] or h < MIN_SIZE[1]:
        return None
    ml, mt, mr, mb = info["monitor"]
    covers = left <= ml and top <= mt and right >= mr and bottom >= mb
    # (with an auto-hidden taskbar a merely maximised window covers the screen too)
    maximised = info["zoomed"] and info["style"] & WS_CAPTION == WS_CAPTION
    return [
        left,
        top,
        w,
        h,
        stack,
        1 if covers and not maximised else 0,
        1 if info["foreground"] else 0,
        "",
        str(info["hwnd"]),
    ]


def to_logical(x, y, w, h, screens):
    """A physical-pixel rectangle in Qt's coordinates. `screens` is a list of
    ((left, top), scale, (width, height)) per screen, in Qt's units: Qt keeps a
    screen's top-left where Windows has it and divides sizes by its scale."""
    cx, cy = x + w / 2, y + h / 2

    def distance(screen):
        (sx, sy), scale, (sw, sh) = screen
        dx = max(sx - cx, 0, cx - sx - sw * scale)
        dy = max(sy - cy, 0, cy - sy - sh * scale)
        return dx * dx + dy * dy

    if not screens:
        return x, y, w, h
    (sx, sy), scale, _ = min(screens, key=distance)
    left, top = sx + (x - sx) / scale, sy + (y - sy) / scale
    right, bottom = sx + (x + w - sx) / scale, sy + (y + h - sy) / scale
    return (
        round(left),
        round(top),
        round(right) - round(left),
        round(bottom) - round(top),
    )


class Desktop:
    """user32 and dwmapi, as much as he needs."""

    def __init__(self):
        self.user = ctypes.WinDLL("user32", use_last_error=True)
        self.dwm = ctypes.WinDLL("dwmapi")
        u = self.user
        H, B = wintypes.HWND, wintypes.BOOL
        self.enum_proc = ctypes.WINFUNCTYPE(B, H, wintypes.LPARAM)
        u.EnumWindows.argtypes = [self.enum_proc, wintypes.LPARAM]
        for name in ("IsWindowVisible", "IsIconic", "IsZoomed"):
            fn = getattr(u, name)
            fn.argtypes, fn.restype = [H], B
        u.GetWindowLongW.argtypes, u.GetWindowLongW.restype = (
            [H, ctypes.c_int],
            wintypes.LONG,
        )
        u.GetWindowTextLengthW.argtypes = [H]
        u.GetClassNameW.argtypes = [H, wintypes.LPWSTR, ctypes.c_int]
        u.GetWindowRect.argtypes = [H, ctypes.POINTER(wintypes.RECT)]
        u.GetWindowThreadProcessId.argtypes = [H, ctypes.POINTER(wintypes.DWORD)]
        u.GetForegroundWindow.restype = H
        u.FindWindowExW.argtypes = [H, H, wintypes.LPCWSTR, wintypes.LPCWSTR]
        u.FindWindowExW.restype = H
        u.MonitorFromWindow.argtypes, u.MonitorFromWindow.restype = (
            [H, wintypes.DWORD],
            ctypes.c_void_p,
        )
        u.GetMonitorInfoW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        u.SetWindowPos.argtypes = [
            H,
            H,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            wintypes.UINT,
        ]
        self.dwm.DwmGetWindowAttribute.argtypes = [
            H,
            wintypes.DWORD,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        self.dwm.DwmGetWindowAttribute.restype = ctypes.c_long

        class MONITORINFO(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.DWORD),
                ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT),
                ("dwFlags", wintypes.DWORD),
            ]

        self.MONITORINFO = MONITORINFO

    def foreground(self):
        return self.user.GetForegroundWindow() or 0

    def info(self, hwnd, foreground):
        """What window_row() decides on, or None if the window can't be read."""
        u = self.user
        if not u.IsWindowVisible(hwnd):
            return None
        cloaked = wintypes.DWORD()
        self.dwm.DwmGetWindowAttribute(
            hwnd, DWMWA_CLOAKED, ctypes.byref(cloaked), ctypes.sizeof(cloaked)
        )
        rect = wintypes.RECT()
        # the frame as drawn: GetWindowRect includes invisible resize borders
        if (
            self.dwm.DwmGetWindowAttribute(
                hwnd,
                DWMWA_EXTENDED_FRAME_BOUNDS,
                ctypes.byref(rect),
                ctypes.sizeof(rect),
            )
            != 0
        ):
            if not u.GetWindowRect(hwnd, ctypes.byref(rect)):
                return None
        monitor = self.MONITORINFO(cbSize=ctypes.sizeof(self.MONITORINFO))
        u.GetMonitorInfoW(
            u.MonitorFromWindow(hwnd, MONITOR_DEFAULTTONEAREST), ctypes.byref(monitor)
        )
        m = monitor.rcMonitor
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        name = ctypes.create_unicode_buffer(256)
        u.GetClassNameW(hwnd, name, 256)
        return {
            "hwnd": hwnd,
            "visible": True,
            "iconic": bool(u.IsIconic(hwnd)),
            "zoomed": bool(u.IsZoomed(hwnd)),
            "cloaked": bool(cloaked.value),
            "pid": pid.value,
            "class": name.value,
            "titled": u.GetWindowTextLengthW(hwnd) > 0,
            "style": u.GetWindowLongW(hwnd, GWL_STYLE) & 0xFFFFFFFF,
            "exstyle": u.GetWindowLongW(hwnd, GWL_EXSTYLE) & 0xFFFFFFFF,
            "rect": (rect.left, rect.top, rect.right, rect.bottom),
            "monitor": (m.left, m.top, m.right, m.bottom),
            "foreground": hwnd == foreground,
        }

    def windows(self, own_pid=None):
        """Other apps' windows as rows, bottom to top, in physical pixels."""
        own_pid = os.getpid() if own_pid is None else own_pid
        handles = []

        def collect(hwnd, _):
            handles.append(hwnd)
            return True

        self.user.EnumWindows(self.enum_proc(collect), 0)
        foreground = self.foreground()
        front = []
        for hwnd in handles:  # EnumWindows goes from the top down
            info = self.info(hwnd, foreground)
            if info and self.is_desktop(hwnd, info["class"]):
                break  # with the desktop brought forward (Win+D), the rest is behind it
            if info and window_row(info, 0, own_pid):
                front.append(info)
        return [window_row(info, i, own_pid) for i, info in enumerate(reversed(front))]

    def is_desktop(self, hwnd, name):
        """Is this the window the desktop (its icons' view) lives in?"""
        return name in ("Progman", "WorkerW") and bool(
            self.user.FindWindowExW(hwnd, None, "SHELLDLL_DefView", None)
        )

    def keep_on_top(self, hwnd):
        """Back above the other always-on-top windows (the taskbar among them),
        without moving or focusing it."""
        HWND_TOPMOST, flags = (
            -1,
            0x0001 | 0x0002 | 0x0010,
        )  # NOSIZE | NOMOVE | NOACTIVATE
        self.user.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, flags)


# ── Desktop icons ───────────────────────────────────────────────────
# Asked of the shell itself (the desktop's IFolderView), so nothing is read
# from or written into Explorer's memory.

CLSID_SHELL_WINDOWS = "9BA05972-F6A8-11CF-A442-00A0C90A8F39"
IID_SHELL_WINDOWS = "85CB6900-4D95-11CF-960C-0080C7F4EE85"
IID_SERVICE_PROVIDER = "6D5140C1-7436-11CE-8034-00AA006009FA"
SID_TOP_LEVEL_BROWSER = "4C96BE40-915C-11CF-99D3-00AA004AE837"
IID_SHELL_BROWSER = "000214E2-0000-0000-C000-000000000046"
IID_FOLDER_VIEW2 = "1AF3A467-214F-4298-908E-06B03E0B39F9"
IID_SHELL_FOLDER = "000214E6-0000-0000-C000-000000000046"
SFGAO_STREAM, SFGAO_FOLDER = 0x00400000, 0x20000000
FWF_NOICONS = 0x1000


class _GUID(ctypes.Structure):
    _fields_ = [("bytes", ctypes.c_ubyte * 16)]

    def __init__(self, text):
        super().__init__()
        self.bytes[:] = uuid.UUID(text).bytes_le


def _call(obj, index, *args):
    """Call method `index` of a COM object; args are (ctype, value) pairs.
    Raises OSError when it fails."""
    table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    proto = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *[t for t, _ in args])
    result = proto(table[index])(obj, *[v for _, v in args])
    if result < 0:
        raise OSError(f"COM method {index} failed: {result & 0xFFFFFFFF:#010x}")
    return result


def _query(obj, iid):
    out = ctypes.c_void_p()
    _call(
        obj,
        0,
        (ctypes.c_void_p, ctypes.byref(_GUID(iid))),
        (ctypes.c_void_p, ctypes.byref(out)),
    )
    return out


def _release(obj):
    if obj:
        table = ctypes.cast(
            obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))
        ).contents
        ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(table[2])(obj)


# ── Power and sound ─────────────────────────────────────────────────


class _POWER(ctypes.Structure):
    _fields_ = [
        ("ac", ctypes.c_ubyte),
        ("flag", ctypes.c_ubyte),
        ("percent", ctypes.c_ubyte),
        ("saver", ctypes.c_ubyte),
        ("life", ctypes.c_ulong),
        ("full_life", ctypes.c_ulong),
    ]


def power_status():
    """(plugged in, battery percent or None)."""
    status = _POWER()
    if not ctypes.WinDLL("kernel32").GetSystemPowerStatus(ctypes.byref(status)):
        return True, None
    percent = status.percent if status.percent <= 100 else None
    return status.ac != 0, percent


CLSID_DEVICES = "BCDE0395-E52F-467C-8E3D-C4579291692E"
IID_DEVICES = "A95664D2-9614-4F35-A746-DE8DB63617E6"
IID_METER = "C02216F6-8C67-4B5B-9D00-D008E73E0064"


class AudioMeter:
    """How loud the default speakers are right now (0 to 1). It reads the level
    Windows shows in its volume mixer: no audio is captured or kept. Calling it
    raises OSError when there's nothing to ask."""

    RENEW = 10.0  # seconds before looking up the default speakers again

    def __init__(self):
        self.meter, self.since = None, 0.0

    def _open(self):
        ole = ctypes.WinDLL("ole32")
        ole.CoInitialize(None)  # Qt has usually done it already
        vp = ctypes.c_void_p
        devices, device, meter = vp(), vp(), vp()
        try:
            if (
                ole.CoCreateInstance(
                    ctypes.byref(_GUID(CLSID_DEVICES)),
                    None,
                    23,  # anywhere
                    ctypes.byref(_GUID(IID_DEVICES)),
                    ctypes.byref(devices),
                )
                < 0
            ):
                raise OSError("no audio devices")
            # GetDefaultAudioEndpoint(render, multimedia)
            _call(devices, 4, (ctypes.c_int, 0), (ctypes.c_int, 1), (vp, ctypes.byref(device)))
            _call(
                device,
                3,  # Activate
                (vp, ctypes.byref(_GUID(IID_METER))),
                (ctypes.c_ulong, 23),
                (vp, None),
                (vp, ctypes.byref(meter)),
            )
            return meter
        finally:
            _release(device)
            _release(devices)

    def __call__(self):
        now = time.monotonic()
        if self.meter is None or now - self.since > self.RENEW:
            self.close()
            self.meter, self.since = self._open(), now
        peak = ctypes.c_float()
        try:
            _call(self.meter, 3, (ctypes.c_void_p, ctypes.byref(peak)))
        except OSError:
            self.close()
            raise
        return peak.value

    def close(self):
        if self.meter is not None:
            _release(self.meter)
            self.meter = None


def desktop_icons():
    """[(name, (x, y, w, h) of the icon image in physical pixels, is a folder)];
    empty when icons are hidden or the shell can't be asked."""
    ole, shlwapi, user = (
        ctypes.WinDLL("ole32"),
        ctypes.WinDLL("shlwapi"),
        ctypes.WinDLL("user32"),
    )
    ole.CoTaskMemFree.argtypes = [ctypes.c_void_p]
    vp = ctypes.c_void_p
    initialised = ole.CoInitialize(None) >= 0  # Qt has usually done it already
    held = []

    def keep(obj):
        held.append(obj)
        return obj

    try:
        windows = vp()
        if (
            ole.CoCreateInstance(
                ctypes.byref(_GUID(CLSID_SHELL_WINDOWS)),
                None,
                4,  # LOCAL_SERVER
                ctypes.byref(_GUID(IID_SHELL_WINDOWS)),
                ctypes.byref(windows),
            )
            < 0
        ):
            return []
        keep(windows)

        class VARIANT(ctypes.Structure):
            _fields_ = [
                ("vt", ctypes.c_ushort),
                ("r", ctypes.c_ushort * 3),
                ("value", ctypes.c_longlong),
                ("pad", ctypes.c_longlong),
            ]

        where, nowhere = VARIANT(vt=3), VARIANT()  # VT_I4: the desktop; VT_EMPTY
        hwnd, dispatch = ctypes.c_long(), vp()
        _call(
            windows,
            15,
            (vp, ctypes.byref(where)),
            (vp, ctypes.byref(nowhere)),  # FindWindowSW
            (ctypes.c_int, 8),
            (vp, ctypes.byref(hwnd)),
            (ctypes.c_int, 1),
            (vp, ctypes.byref(dispatch)),
        )
        if not dispatch:
            return []
        keep(dispatch)
        provider = keep(_query(dispatch, IID_SERVICE_PROVIDER))
        browser = vp()
        _call(
            provider,
            3,
            (vp, ctypes.byref(_GUID(SID_TOP_LEVEL_BROWSER))),  # QueryService
            (vp, ctypes.byref(_GUID(IID_SHELL_BROWSER))),
            (vp, ctypes.byref(browser)),
        )
        keep(browser)
        view = vp()
        _call(browser, 15, (vp, ctypes.byref(view)))  # QueryActiveShellView
        keep(view)
        view_hwnd = vp()
        _call(view, 3, (vp, ctypes.byref(view_hwnd)))  # GetWindow
        folder_view = keep(_query(view, IID_FOLDER_VIEW2))
        flags = ctypes.c_ulong()
        _call(folder_view, 25, (vp, ctypes.byref(flags)))  # GetCurrentFolderFlags
        if flags.value & FWF_NOICONS:
            return []
        mode, size = ctypes.c_int(), ctypes.c_int()
        _call(
            folder_view, 36, (vp, ctypes.byref(mode)), (vp, ctypes.byref(size))
        )  # GetViewModeAndIconSize
        folder = vp()
        _call(
            folder_view,
            5,
            (vp, ctypes.byref(_GUID(IID_SHELL_FOLDER))),
            (vp, ctypes.byref(folder)),
        )
        keep(folder)
        count = ctypes.c_int()
        _call(
            folder_view, 7, (ctypes.c_uint, 2), (vp, ctypes.byref(count))
        )  # ItemCount(SVGIO_ALLVIEW)

        origin = wintypes.POINT(0, 0)
        user.ClientToScreen.argtypes = [vp, ctypes.POINTER(wintypes.POINT)]
        user.ClientToScreen(view_hwnd, ctypes.byref(origin))
        user.GetDpiForWindow.argtypes = [vp]
        side = round(size.value * (user.GetDpiForWindow(view_hwnd) or 96) / 96)

        shlwapi.StrRetToStrW.argtypes = [vp, vp, ctypes.POINTER(vp)]
        icons = []
        for index in range(count.value):
            item = vp()
            try:
                _call(
                    folder_view, 6, (ctypes.c_int, index), (vp, ctypes.byref(item))
                )  # Item
                at = wintypes.POINT()
                _call(
                    folder_view, 11, (vp, item), (vp, ctypes.byref(at))
                )  # GetItemPosition
                strret = ctypes.create_string_buffer(272)
                _call(
                    folder, 11, (vp, item), (ctypes.c_ulong, 0), (vp, strret)
                )  # GetDisplayNameOf
                text = vp()
                if shlwapi.StrRetToStrW(strret, item, ctypes.byref(text)) < 0:
                    continue
                name = ctypes.wstring_at(text)
                ole.CoTaskMemFree(text)
                attrs = ctypes.c_ulong(SFGAO_FOLDER | SFGAO_STREAM)
                items = (vp * 1)(item)
                _call(
                    folder,
                    9,
                    (ctypes.c_uint, 1),
                    (vp, items),
                    (vp, ctypes.byref(attrs)),
                )  # GetAttributesOf
                is_dir = (
                    bool(attrs.value & SFGAO_FOLDER) and not attrs.value & SFGAO_STREAM
                )  # (a zip is both)
                icons.append(
                    (name, (origin.x + at.x, origin.y + at.y, side, side), is_dir)
                )
            except OSError:
                continue
            finally:
                if item:
                    ole.CoTaskMemFree(item)
        return icons
    except (OSError, ValueError):
        return []
    finally:
        for obj in reversed(held):
            _release(obj)
        if initialised:
            ole.CoUninitialize()


# ── Wallpaper, pointer ──────────────────────────────────────────────


def wallpaper_state():
    """Something that changes when the wallpaper does: the chosen picture, and
    when Windows last redrew its copy of it (each slideshow turn too)."""
    path = ctypes.create_unicode_buffer(520)
    ctypes.windll.user32.SystemParametersInfoW(
        0x0073, 520, path, 0
    )  # SPI_GETDESKWALLPAPER
    copy = os.path.join(
        os.environ.get("APPDATA", ""),
        "Microsoft",
        "Windows",
        "Themes",
        "TranscodedWallpaper",
    )
    try:
        drawn = os.stat(copy).st_mtime_ns
    except OSError:
        drawn = None
    return path.value, drawn


def cursor_size():
    """The pointer's size setting (32 is the default)."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Cursors") as key:
            return int(winreg.QueryValueEx(key, "CursorBaseSize")[0])
    except (OSError, ValueError, TypeError):
        return 32


# ── Opening things ──────────────────────────────────────────────────


def protocol_registered(scheme):
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, scheme) as key:
            winreg.QueryValueEx(key, "URL Protocol")
        return True
    except OSError:
        return False


def reset_dll_search():
    """A packaged app points DLL loading at its own folder, and programs it
    starts inherit that: put it back before starting any."""
    if WINDOWS and getattr(sys, "frozen", False):
        ctypes.windll.kernel32.SetDllDirectoryW(None)


_SHORTCUT_SCRIPT = """
$ErrorActionPreference = 'Stop'
$link = (New-Object -ComObject WScript.Shell).CreateShortcut($env:CLAWD_LINK)
$link.TargetPath = $env:CLAWD_TARGET
$link.Arguments = $env:CLAWD_ARGS
$link.WorkingDirectory = $env:CLAWD_DIR
$link.IconLocation = $env:CLAWD_ICON
$link.Description = 'Clawd, the Claude Code mascot, living on your desktop'
$link.Save()
"""


def make_shortcut(path, command, icon):
    """A .lnk at `path` running `command` (a list: program, then arguments).
    The values go through the environment, so no path needs quoting in the script."""
    env = dict(
        os.environ,
        CLAWD_LINK=os.path.abspath(path),
        CLAWD_TARGET=command[0],
        CLAWD_ARGS=subprocess.list2cmdline(command[1:]),
        CLAWD_DIR=os.path.dirname(command[-1]),
        CLAWD_ICON=icon,
    )
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", _SHORTCUT_SCRIPT],
        env=env,
        check=True,
        timeout=30,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
