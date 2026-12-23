#!/usr/bin/python3
"""Close windows in an isolated X11 session and check which one is focused."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

repo = Path(__file__).resolve().parent.parent
CLIENT = """import ctypes as C, time
x=C.CDLL('libX11.so.6');x.XOpenDisplay.restype=C.c_void_p
x.XDefaultRootWindow.argtypes=[C.c_void_p];x.XDefaultRootWindow.restype=C.c_ulong
x.XCreateSimpleWindow.argtypes=[C.c_void_p,C.c_ulong]+[C.c_int]*2+[C.c_uint]*3+[C.c_ulong]*2
x.XCreateSimpleWindow.restype=C.c_ulong
x.XMapWindow.argtypes=[C.c_void_p,C.c_ulong];x.XSync.argtypes=[C.c_void_p,C.c_int]
d=x.XOpenDisplay(None);w=x.XCreateSimpleWindow(d,x.XDefaultRootWindow(d),0,0,300,200,0,0,0x557799)
x.XMapWindow(d,w);x.XSync(d,0);print(w,flush=True);time.sleep(120)
"""


def run(*command):
    return subprocess.run(command, text=True, capture_output=True, timeout=10).stdout.strip()


def active():
    value = run("xprop", "-root", "_NET_ACTIVE_WINDOW").split()[-1]
    return int(value, 16) if value.startswith("0x") else 0


def wait(predicate, message):
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(.03)
    raise AssertionError(message)


def geometry(window):
    values = dict(line.split("=", 1) for line in
                  run("xdotool", "getwindowgeometry", "--shell", str(window)).splitlines())
    return [int(values[key]) for key in ("X", "Y", "WIDTH", "HEIGHT")]


def center(window):
    time.sleep(.2)
    x, y, width, height = geometry(window)
    run("xdotool", "mousemove", str(x + width // 2), str(y + height // 2))


def select(window):
    """Select by hovering, then park the pointer on the bar."""
    center(window)
    wait(lambda: active() == window, "Pointer did not select the window")
    run("xdotool", "mousemove", "0", "0")
    time.sleep(.1)
    assert active() == window, "Parking the pointer moved the focus"


processes = []
windows = []


def launch():
    process = subprocess.Popen([sys.executable, "-c", CLIENT], stdout=subprocess.PIPE, text=True)
    processes.append(process)
    window = int(process.stdout.readline())
    wait(lambda: active() == window, "New window was not focused")
    windows.append((window, process))
    return window


def reset(count):
    for _, process in windows:
        process.kill()
        process.wait()
    windows.clear()
    wait(lambda: active() == 0, "Windows were not removed")
    run("xdotool", "mousemove", "0", "0")
    return [launch() for _ in range(count)]


def under_pointer():
    line = run("xdotool", "getmouselocation", "--shell")
    return int(dict(item.split("=", 1) for item in line.splitlines())["WINDOW"])


with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as directory:
    work = Path(directory)
    config = work / "config/kinetixos"
    config.mkdir(parents=True)
    for name in ("hotkeys.toml", "themes.toml", "window-rules.toml"):
        shutil.copy(repo / "config" / name, config / name)
    (work / "run").mkdir(mode=0o700)
    os.environ.update(HOME=str(work / "home"), XDG_CONFIG_HOME=str(work / "config"),
                      XDG_DATA_HOME=str(work / "data"), XDG_RUNTIME_DIR=str(work / "run"))
    (work / "home").mkdir()
    dwm = subprocess.Popen([os.environ.get("DWM_BINARY", str(repo / "dwm"))])
    processes.append(dwm)
    try:
        wait(lambda: "window id" in run("xprop", "-root", "_NET_SUPPORTING_WM_CHECK"), "dwm did not start")

        # Keyboard use: with the pointer elsewhere, focus returns to the last window used.
        first, second, third, fourth = reset(4)
        select(second)
        select(fourth)
        run("xdotool", "key", "super+q")
        wait(lambda: active() not in (0, fourth), "Closing did not select a window")
        assert active() == second, "Closing ignored the focus history"
        run("xdotool", "key", "super+q")
        wait(lambda: active() not in (0, second), "Second close did not select a window")
        assert active() == third, "Second close ignored the focus history"

        # Pointer use: the window that moves under the pointer is the next to close.
        first, second, third, fourth = reset(4)
        for target in (second, None):
            target = target or active()
            center(target)
            wait(lambda: active() == target, "Pointer did not select the window")
            run("xdotool", "key", "super+q")
            wait(lambda: active() not in (0, target), "Closing did not select a window")
            time.sleep(.2)
            assert active() == under_pointer(), "Focus and pointer disagree after closing"

        # A window that closes in the background must not move the focus.
        first, second, third, fourth = reset(4)
        select(third)
        windows[1][1].kill()
        time.sleep(.5)
        assert active() == third, "A background close moved the focus"
        assert dwm.poll() is None, "dwm exited"
    finally:
        for process in reversed(processes):
            if process.poll() is None:
                process.kill()
            process.wait()

print("Focus after closing windows: PASS")
