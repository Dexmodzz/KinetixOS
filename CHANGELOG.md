# Changelog

All notable project changes are documented here. This project follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and uses semantic
versions from `config.mk`.

## [Unreleased]

## [2.0.0] - 2026-12-24

### Changed

- The login screen has a new wallpaper without the dot pattern, and a small
  KinetixOS logo at the top left on any screen size. The old logo was cut off at
  the bottom left. Existing systems get it by running `install.sh` again.
- New installations from the ISOs are named `KinetixOS` instead of `fedora`. The
  name can be changed in the installer's network screen. Existing systems keep
  their name.
- The release helper refuses release notes with a "Not tested" section or similar
  wording. `--check-notes FILE` runs the same check alone.

## [1.4.0] - 2026-12-24

### Fixed

- Update Center refreshes by itself when it opens and when a desktop update
  finishes, and retries a provider that was briefly busy.
- Refresh in Update Center now really checks KinetixOS again. It reused a result
  up to five minutes old, so a finished update or a new login kept showing as
  pending.
- Windows no longer cover the panel after a monitor is connected, disconnected or
  turned off. dwm forgot the remaining panel when two briefly shared a screen.

## [1.3.0] - 2026-12-23

### Fixed

- NVIDIA hybrid laptops no longer race the graphics driver at login. LightDM now
  waits for `nvidia-drm` before starting Xorg, which could otherwise leave a
  black screen after a kernel update. Existing installations get the setting by
  running `install.sh` again; the Update Center does not add it.

## [1.2.0] - 2026-12-23

### Fixed

- Closing a window no longer always selects the main window. Focus moves to the
  window that takes its place under the pointer, or else to the last one used,
  so closing several windows in a row no longer closes the wrong one. A window
  that closes in the background leaves the focus alone.

## [1.1.0] - 2026-12-23

### Changed

- Applications opened from a terminal, such as a browser from a link, now open
  beside it instead of replacing it. Existing window rules are preserved; set
  `isterminal=0` on their terminal rules to get the same behavior.
- The graphical installer no longer offers the installation source and software
  selection screens. A read-only KinetixOS entry shows the repository and
  package state, retries unreachable repositories and keeps the installation
  from starting until they are ready.

### Fixed

- Include the Intel Wi-Fi firmware packages in both images and repair them on
  source updates. Intel adapters such as the AX210 had no Wi-Fi after install.
  The matching Intel Bluetooth firmware is installed with them, and image capture
  now fails if either is missing.

## [1.0.0] - 2026-12-23

### Added

- Window overview (`Super+Tab`): searchable cards for the windows on every tag,
  with static thumbnails. Existing user hotkey files are preserved.
- Clipboard history (`Super+V`), off by default, with an unprivileged observer
  that rejects password managers and sensitivity-marked copies.
- Panel Update Center for Fedora, desktop, Flatpak and mise updates.
- Optional Calendar and Weather panel widgets, a clock seconds option, and a
  keyboard layout pill shown when two or more layouts are configured.
- Optional floating-window titlebars (`titlebars` and `titlebar_tags` in
  `themes.toml`), off by default.
- Settings > Appearance > Window layout: Tile, Floating, Monocle and Dwindle
  choices, master sizing and per-tag tile gaps.
- `fullscreen`, `fakefullscreen` and `ignoresizehints` window rules, and
  `alwaysontop` for unmanaged overlays.
- Hidden Wi-Fi networks, random wallpaper cycling with a configurable interval,
  and keyboard layout switch options in Settings > Input.
- Bundled GTK and Qt palettes for every shipped theme, including macOS Tahoe
  and Moderno morbido.
- Optional AI diagnosis of crashed or hung windows, with KinetixOS skills. See
  [AI assistance](docs/AI-ASSIST.md).
- Offered first package update on fresh images, DNF5 prompts that default to
  Yes, and automatic time synchronization with systemd-timesyncd.

### Changed

- Fedora 45 Server Network Install 1.4 is the base of both installer images.
  Fedora 44 remains supported for existing systems and source updates.
- `Super+Tab` opens the window overview instead of the previous tag on new
  accounts. Settings opens as a compact floating window instead of fullscreen.
- Desktop updates build the official revision independently of the local source
  checkout and keep the previous data tree for recovery.
- The recommended profile installs Thunar, and every profile installs GNOME
  Keyring with its PAM module.
- Skip the Numix and Deepin GTK theme packages, which Fedora 45 no longer ships.

### Fixed

- Include `NetworkManager-wifi`, `wpa_supplicant` and `wireless-regdb` in both
  images and repair them on source updates.
- Patch the GRUB menu inside the EFI System Partition, so UEFI USB boots use the
  KinetixOS Kickstart.
- Keep Fedora-owned update repositories and their signing keys on new installs.
- Show panel icons for applications whose window class is not an icon name.
- Kitty follows the selected theme instead of a fixed palette.

## [0.3.0] - 2026-11-07

### Added

- "macOS Tahoe" theme: dark system colors, a translucent macOS-style menu bar
  (KinetixOS logo, bold app name, numbered workspaces, clock before the power
  button), a dock with favorites, running dots and smooth hover magnification
  (the pill lengthens with the icons, which rise above it without a blurred
  band), dual_kawase blur behind the bar and the dock, and the periwinkle
  accent of Moderno morbido (#A6B4FF) in the shell, GTK3, GTK4 and the
  terminal.
- Dock context menu (right click): actions for the clicked app, the open
  apps, a list of installed apps to add to or remove from the dock, the dock
  edge, a Trash switch, auto-hide (the dock slides away and comes back when
  the pointer touches its screen edge) and a hide action. An optional Trash (shown by default)
  closes the dock: click opens it, right click empties it. Control Center > Bar Widgets has a Dock switch and
  a Left/Bottom/Top/Right position. Preferences live in
  `~/.config/kinetixos/dock.json`; pinned apps start from the style's
  `dock_apps`.
- Style keys `bar_layout`, `bar_opacity`, `dock`, `dock_icon_size`,
  `dock_magnify`, `dock_radius`, `dock_opacity`, `dock_apps`, `blur` and
  `gtk_css`. Their defaults keep every existing theme unchanged.
- dwm reserves a dock window on any edge (its `_NET_WM_STRUT` left, right,
  top or bottom) separately from the top panel; a top dock sits under it.
- `dwm-quickshell-launcher launch-id DESKTOP-ID`.

### Changed

- macOS Tahoe is the default theme for new installs (`[active] theme` in
  the shipped `themes.toml`). Existing user `themes.toml` files are unchanged.
- The runtime TOML parser limit is 1024 entries (was 512), so the shipped
  themes file has room for more themes.

### Fixed

- Opening a shell menu no longer blurs the whole screen: Picom ignores the
  global `blur-background` once a rules list exists, so the generated rules
  now turn blur off for every window and back on only for the bar and dock.
- The dock and the panel see running apps and occupied workspaces again:
  `dwm-quickshell-state` now reads `_NET_CLIENT_LIST`, which xprop prints
  with a colon instead of an equals sign.

## [0.2.0] - 2026-11-07

### Added

- "Moderno morbido" theme: night blue with a periwinkle accent, three rounded
  bar islands, a restyled Application Index launcher, 12 px window gaps,
  2 px borders, and Picom rounded corners and shadows.
- Optional theme style profiles (`style = "NAME"` with a `[style.NAME]`
  section in `themes.toml`) for shell radii, bar layout, fonts, dwm gaps and
  borders, and Picom corners and shadows. Themes without one are unchanged.
- Optional `shell_*` theme colors that separate shell surfaces and text roles
  from the terminal palette.
- `dwm-settings-theme merge-shipped`, run on install and update, adds newly
  shipped themes and style profiles to an existing user `themes.toml`.
- The installer downloads the Outfit font (SIL OFL 1.1) for the soft style.
- The soft bar shows the KinetixOS logo, with transparent gaps between the
  bar islands.

## [0.1.0] - 2026-10-20

### Added

- First independent KinetixOS release: a Fedora-only X11 desktop built on a
  patched dwm, the managed Quickshell shell, Settings, Control Center, desktop
  source updates from `github.com/Dexmodzz/KinetixOS`, and Fedora image and
  existing-system installers.
- New KinetixOS logo for the panel, LightDM greeter and Anaconda installer.
- Dwindle layout (`[D]`) as the default tiling layout, with configurable gaps.
- Make a connected external monitor the only, primary display whether the
  laptop lid is open or closed, and restore the laptop panel when it is
  unplugged. The layout is applied at session start and `dwm-hdmi-watch`
  follows hotplug events for the lifetime of its X server.
- Seed the Thunar side pane once per account: Home and Trash on top, then the
  Documents, Pictures, Music and Download folders as bookmarks, with Recent,
  Desktop and Computer/File System hidden. Folders are resolved through
  xdg-user-dirs, so localized names and any user name work.
- The standard and NVIDIA installer ISOs ask, before Anaconda's UI, whether to
  install the Fedora gaming packages and the dwm font size, modifier key,
  master-area ratio and master window count. Gaming packages are installed only
  on yes. The questions need a screen and keyboard (a Proxmox VM console works).
- The installer ISOs create the XDG user folders during installation, so the
  Thunar side pane bookmarks Documents, Pictures, Music and Downloads from the
  first login, as with `install.sh --profile full`.
- The installer ISOs download the default wallpapers into
  `~/Pictures/backgrounds`, so a fresh install no longer starts on a black
  background.
- `install.sh` offers the proprietary NVIDIA driver (`akmod-nvidia` from RPM
  Fusion) when it detects an NVIDIA GPU. The prompt defaults to no; use
  `--install-nvidia` or `--skip-nvidia` for unattended installs.
- `install.sh` offers to boot to `graphical.target` when a display manager is
  enabled but the system boots to a TTY, so LightDM starts after installation
  on Fedora Server. Use `--enable-graphical-login` or `--skip-graphical-login`
  for unattended installs.

### Changed

- Configuration, data and state now live under `kinetixos` directories
  (`~/.config/kinetixos`, `~/.local/share/kinetixos`,
  `~/.local/state/kinetixos`, `/var/lib/kinetixos`).
- Wallpapers are downloaded from `github.com/Dexmodzz/my-background`.
- Install Gamescope from the official Fedora repositories instead of a COPR.
  Fedora 44 ships Gamescope 3.16.29, which includes the upstream SDL shutdown
  fix (ValveSoftware/gamescope#2246); the gaming profile now only enables RPM
  Fusion nonfree for Steam.
- Cursor warp is off by default (`cursorwarp = 0`).

### Fixed

- Show the LightDM greeter on a connected external monitor when the laptop lid
  is closed, and stop the lid switch from suspending the laptop at the greeter.
- Keep Settings panes hidden and disabled while they load asynchronously, so
  controls never flash usable before their data arrives.
