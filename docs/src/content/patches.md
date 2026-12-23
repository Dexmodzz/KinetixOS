---
title: How KinetixOS Works
description: A plain-language guide to the window management, shell, live configuration, utilities, and multi-monitor behavior behind KinetixOS.
navLabel: How It Works
eyebrow: Under the hood
---

# How KinetixOS Works

KinetixOS uses a maintained fork of
[dwm](https://dwm.suckless.org/), a compact window manager for X11. A window
manager controls where application windows appear, how they are arranged, and
which window receives input. Unlike a full desktop environment, upstream dwm
focuses on this core job and is configured primarily in source code.

The dwm community traditionally distributes optional features as source-code
"patches." KinetixOS already integrates and maintains a curated set of those
ideas alongside its own runtime configuration, Quickshell desktop layer,
Settings experience, and system helpers. Users do not need to find or apply
patches themselves.

This page documents the major technical additions to the window-manager core
and how they support the complete desktop experience.

---

## Window Management Patches

### Pertag
Each tag independently remembers its layout, master count, and master/stack sizing. Switching tags restores the previous layout for that tag.

### Cfact
Assign per-window size weights within the stack area. Windows are no longer forced to equal height.

| Keys | Action |
|------|--------|
| `Super` + `Shift` + `H` | Grow this window's slot |
| `Super` + `Shift` + `L` | Shrink this window's slot |
| `Super` + `Shift` + `O` | Reset to equal sizing |

### Movestack
Reorder windows within the stack without using the mouse.

| Keys | Action |
|------|--------|
| `Super` + `Shift` + `J` | Move window down |
| `Super` + `Shift` + `K` | Move window up |

### Window Swallowing
Off by default: a GUI application launched from a terminal opens beside it. When enabled, the application replaces the terminal in the layout and closing it brings the terminal back.

Enable it per terminal in `~/.config/kinetixos/window-rules.toml`, then open a new terminal:
```toml
{ class="Alacritty", isterminal=1 },
```

### Focus Modes and Fullscreen

`Super` + `M` toggles the monocle layout and the bar; it does not request
per-window EWMH fullscreen. Actual fullscreen is requested by the application
or configured through a window rule. The saved pre-focus layout is shared
across tags and monitors.

| Mode | Keys | Description |
|------|------|-------------|
| Monocle focus mode | `Super` + `M` | Toggles monocle and the bar; the saved layout is process-global |
| Fake fullscreen | `Super` + `Shift` + `Y` | Looks fullscreen, bar still usable |
| EWMH fullscreen | Application or window rule | Real per-window fullscreen; no default binding |

To use monocle without the bar toggle, bind `setlayout` with `layout_idx=2`.

---

## Bar & EWMH

### Quickshell Integration
The managed Quickshell layer reads dwm workspace and active-window state through
EWMH-compatible helpers so the panel stays synchronized with X11 state.
The Control Center includes a Power page for screen DPMS and automatic locking
settings backed by `${XDG_CONFIG_HOME:-$HOME/.config}/kinetixos/power.conf`.

### EWMH Compliance
Implements `_NET_WM_STATE`, `_NET_CURRENT_DESKTOP`, `_NET_NUMBER_OF_DESKTOPS`, and related atoms so external tools and taskbars work correctly.

### Window Icons
Title bar icons via `_NET_WM_ICON`. Applications that set this atom display their icon in the bar.

### Systray
A built-in system tray is compiled in and can be configured in `config.h`.

---

## Visual

### Noborder
When only one window is visible on a tag, its border is automatically removed for a cleaner look. Borders return when a second window appears.

### Cursor Warp
Off by default. With `cursorwarp = 1` in `config.h`, when focus moves to a different window or monitor (via keyboard), the mouse cursor warps to the center of the newly focused window.

---

## Live Configuration

### TOML Hotkeys (`hotkeys.toml`)
Keybindings are parsed from `config/hotkeys.toml` at runtime. Edit and save — bindings update without recompiling or restarting dwm.

### TOML Themes (`themes.toml`)
Colors for dwm, terminal, GTK, and Qt are sourced from `config/themes.toml`.
Save the file to apply a new theme instantly across supported apps.

---

## Scripts & Utilities

| Script | Description |
|--------|-------------|
| `dwm-controlcenter` | Quickshell control center (`Super`+`F1`) |
| `dwm-keybinds` | Searchable keybind viewer (`Super`+`/`) |
| `dwm-quickshell-launcher` | Indexes desktop entries and launches ChatGPT with a native-first web fallback |
| `dwm-screenshot` | Cursor-free `maim` wrapper (screen, full, gui, clip modes) |
| `dwm-settings-theme` | Previews, applies, resets, and recovers theme selection transactionally |
| `theme-apply.sh` | Converges the active theme from user or managed `themes.toml` across supported apps |
| `webapp-create` | Creates a web app shortcut |
| `webapp-launch` | Launches a URL as a standalone web app window |
| `autostart.sh` | Runs programs on dwm start |
| `check-deps.sh` | Checks all required dependencies |
| `disable-powersaving` | Disables DPMS and screen blanking |

---

## Multi-Monitor

Xinerama support splits tags across monitors (for example 1-4 and 5-9 with
two monitors); each panel shows its monitor's tags. Windows can be moved
between monitors with `Super` + `Shift` + `,`/`.`.
