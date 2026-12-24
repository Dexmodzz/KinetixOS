---
title: Fedora Installation
description: Install the complete KinetixOS Fedora X11 desktop from an image or onto an existing Fedora system.
navLabel: Installation
eyebrow: Start here
---

# Fedora Installation

> **KinetixOS is Fedora-only.** Fedora Linux with Xorg is required for every
> supported installation, package, test, and release path.

The installer images target Fedora 45 x86_64. Fedora 44 remains supported for
existing-system installation, source updates and desktop runtime. Supported
source updates also install missing Wi-Fi packages on existing systems.

## Dependencies

See [Desktop Dependencies](/dependencies.html) for a component-by-component
breakdown of the window manager, shell, services, applications, build tools,
and the differences between installation profiles and image variants.

## Fedora ISO (Recommended for a New Installation)

Download the installer from the
[latest release](https://github.com/Dexmodzz/KinetixOS/releases/latest):

| File | Use it for |
|---|---|
| `kinetixos.iso` | Any graphics card, with the open-source drivers |
| `kinetixos-nvidia.iso` | NVIDIA cards: adds the RPM Fusion `akmod-nvidia` driver and disables Nouveau |
| `SHA256SUMS` | Checking that the download is complete |

Use the standard ISO unless you want the proprietary NVIDIA driver. Both are
based on the Fedora 44 Server network installer for x86_64: packages are
downloaded from Fedora, RPM Fusion and the Brave repository during
installation, so the computer needs a working internet connection.

Both install LightDM, dwm, Quickshell, Brave Origin, Celluloid, mpv, sxiv,
Thunar, Alacritty, fonts, Papirus icons, Gear Lever, and `maim` with region
capture and clipboard support. New accounts use Brave Origin for web
browsing, Celluloid for audio and video, sxiv for images, Thunar for folders,
and Alacritty for the terminal; change them in Settings > Defaults.

### Installer ISO questions

Both ISOs ask a few questions on a text screen before the graphical installer
opens. Press Enter to accept the
default shown in brackets:

| Question | Default |
|---|---|
| Enable RPM Fusion nonfree for Fedora gaming packages? | no |
| Interface font size | 12 |
| Primary modifier key (`super` or `alt`) | super |
| Default master-area ratio | 0.55 |
| Default number of master windows | 1 |

Steam, Gamescope, GameMode and MangoHud are installed only if you answer yes
to the gaming question. The installer waits until every question is answered;
it never continues on its own.

You need a screen and keyboard: a physical machine, or a virtual machine
console such as Proxmox VE (noVNC or SPICE) or virt-manager. Serial-only
consoles and Anaconda's `inst.vnc` or `inst.rdp` modes are not supported.

The ISO builds dwm with a 60 Hz refresh rate and cursor warp off. Change the
refresh rate later in Settings.

The installer creates your localized user folders (Documents, Pictures, Music,
Downloads), so Thunar's side pane shows them as bookmarks from the first login.
It also downloads the default wallpapers into
`~/Pictures/backgrounds`. If that download fails, the background stays plain;
add your own images to that folder, or run
`git clone https://github.com/Dexmodzz/my-background.git ~/Pictures/backgrounds`.

### Verify the Image

Put `SHA256SUMS` in the same folder as the ISO and run:

```sh
sha256sum --ignore-missing -c SHA256SUMS
```

Your ISO must report `OK`; do not continue with a mismatch.

### Install from USB

1. Write the ISO as a disk image to an **8 GB or larger USB drive** using a USB
   image writer. This erases the USB drive; copying the ISO file onto it is not
   the same as writing the image.
2. Boot the USB and use the default media-test/install entry. Qualification used
   Secure Boot disabled; Secure Boot support is not verified.
3. Answer the [installer questions](#installer-iso-questions) on the text
   screen.
4. In the graphical installer, select your language and keyboard, time zone,
   installation disk and partition layout. The computer is named `KinetixOS`;
   change it under **Network & Host Name** if you have more than one on the same
   network. Create your user account and select administrator access. The installation source and package set are fixed and
   have no screens of their own; the greyed-out **KinetixOS** entry only shows
   whether they are ready. If it reports unreachable repositories, check
   **Network & Host Name**: the installer retries by itself.
5. Review the proposed disk changes and choose **Begin Installation**.
   Installation downloads the packages, then runs the KinetixOS installer for
   your user; this takes longer than a plain Fedora install.
6. Once installation finishes, reboot and remove the USB. The system boots to
   the LightDM login screen; log in with the **dwm** session. The desktop is
   already installed; you do not need to run the existing-system installer
   below.

`Super` is usually the Windows key. Open the default file manager with `Super+E`, open a terminal
with `Super+X`, take a screenshot of the active monitor with `Super+P`, select
a region with `Super+Shift+P`, or copy a region to the clipboard with
`Super+Ctrl+P`.

### Disk layout

Both installer ISOs default to regular partitions with `/home` as an
ordinary directory on the root (`/`) filesystem, sharing its free space. The XFS root partition grows to use the selected
drive's available capacity after boot partitions, without the Fedora Server
automatic-layout size cap. Anaconda
creates the boot partitions required by BIOS or UEFI. Select the intended
installation drive in Anaconda and review any destructive storage changes before
confirming. Fedora Anaconda may initially select every attached disk when
loading Kickstart: deselect all drives you do not intend to install onto. The
public profiles do not authorize disk erasure or bypass storage review. Custom
partitioning remains available for a different layout.

## Manual Install

### 1. Clone the checkout

For a first-time source install:

```bash
git clone https://github.com/Dexmodzz/KinetixOS.git
cd KinetixOS
```

If you already have a checkout, enter that directory instead of cloning again.
Run the remaining commands from it; a new terminal must `cd` into the checkout
first.

### 2. Dependencies

The supported dependency path is the installer because it resolves Fedora
package names from the shared map:

```bash
./install.sh --dry-run --non-interactive --profile core
./install.sh --profile recommended
```

Use `core` for the required build/X11/session packages, Alacritty, and media applications,
`recommended` for the complete everyday desktop, or `full` for optional extras
such as file-manager integration, wallpapers, and
display-manager setup. On x86_64 Fedora, `full` can also install Steam,
Gamescope, GameMode, and MangoHud after repository approval.
Every profile includes GNOME Keyring and its PAM module for credential storage
and support for automatic unlock at password login. Unlock also requires the
display manager's PAM stack to load `pam_gnome_keyring.so` and matching account
and keyring passwords; installing the packages does not configure PAM services.
The installer separately asks before enabling RPM Fusion nonfree for Steam;
Gamescope comes from the official Fedora repositories. Declining skips the
gaming subset without affecting other full-profile extras.

### 3. Build and synchronize

The installer above already builds and installs the desktop. For later source
changes, preserve an existing compile-time configuration and synchronize with:

```bash
test -f config.h || cp config.def.h config.h
./scripts/dev-sync-install.sh
```

For later source-checkout updates, run the same command so the binary,
installed helpers, managed Quickshell configuration, and data copy stay at one
revision. Run `./scripts/dev-sync-install.sh --check` after any requested
session restart to verify the active runtime.

### Automated Installer

```bash
./install.sh
```

The script requires `ID=fedora` before handling dependency installation, font
copying, display-manager integration, or config placement. Every other
operating-system identity is rejected before changes are made.
Existing user configuration and `.xinitrc` files are preserved. Upgrades remove
the known legacy `dwm-graphical-session.service` and
`wm-graphical-session.service` early-start configuration so XDG applications
start only after the X11 display environment is available; customized user
units are disabled from early startup but otherwise preserved.

System files are installed with `sudo`, while configuration and data under the
user's XDG directories are installed as that user.

Every profile and installer ISO defaults to Alacritty without Herdr. With the
explicit `--install-herdr` option, the repository downloads the official
`https://herdr.dev/install.sh` into an isolated staging directory and verifies
repository-pinned SHA-256 checksums for both that installer and its resulting
Herdr binary before copying it into `~/.local/bin`. A checksum mismatch or
network failure leaves Alacritty usable and reports the Herdr failure. When the
`codex` or `claude` command is already available, the helper also runs Herdr's
matching `integration install` command so native Codex and Claude Code sessions
can be restored. Integration failures are reported separately from binary
installation failures.

When matching vendor XDG entries exist for Picom, the polkit agent, or Light
Locker, the installer copies each entry to the user autostart directory and
adds only the dwm session exclusion. Original commands and vendor session
guards remain intact, no entry is created when the vendor entry is absent, and
existing user entries are preserved.

Installer package profiles are selected with `DWM_INSTALL_PROFILE`:

- `core`: required build packages, X11/session runtime, Alacritty, Celluloid, mpv,
  and sxiv. Fresh accounts receive Celluloid audio/video and sxiv image defaults
  for their advertised formats. Existing MIME preference files are preserved;
  change these in Settings > Defaults when updating an existing account. Herdr is
  skipped unless `--install-herdr` is provided.
- `recommended`: `core` plus the recommended desktop layer such as Quickshell,
  Picom, Feh, Dex, Thunar, fonts, theming, screenshot, audio, Bluetooth control and
  tray tools, brightness tools, Flatpak, the GTK desktop portal, PackageKit,
  AccountsService, CUPS, and the Fedora printer configuration tool, which
  Settings > System uses for updates, accounts, and printers. The profile also adds Flathub for
  the target user, installs Gear Lever as the default AppImage manager, installs
  the available Fedora GTK theme packages, and installs Nordic system-wide for
  the default Nord theme. Source-checkout synchronization does not infer this
  profile from independently installed programs.
- `full`: `recommended` plus optional extras such as Thunar SMB-share
  browsing, network tray utilities,
  wallpapers, and display-manager setup. x86_64 Fedora full installs also
  include Steam, Gamescope, and 64-bit and 32-bit GameMode and MangoHud support
  after separate repository approval.
  The installer enables RPM Fusion nonfree for Steam, installs Gamescope from
  Fedora, then adds the invoking user to the `gamemode`
  group; log out and back in before using its privileged tuning helpers.

The default is `full`. To add packages that a newer version needs to an
existing installation, rerun `./install.sh --profile recommended` (or `full`);
a dry run previews the added packages first. The installer does not remove
packages or alter the host SELinux policy.
If `maim` is unavailable in the enabled Fedora repositories, the installer
skips that add-on instead of failing the desktop install and reports that the
screenshot hotkeys are unavailable.

For a minimal install:

```bash
DWM_INSTALL_PROFILE=core ./install.sh
```

The same profile can be selected with a flag:

```bash
./install.sh --profile core
```

Interactive runs print the resolved package plan before prompting. For CI,
packaging checks, or scripted validation, use the non-interactive flags:

```bash
./install.sh --dry-run --non-interactive --profile core
./install.sh --non-interactive --yes --profile recommended
./install.sh --non-interactive --yes --profile full --enable-fedora-gaming-repos
```

Without `--enable-fedora-gaming-repos`, unattended Fedora full installs skip
Steam, Gamescope, GameMode, and MangoHud rather than changing repository trust.

### NVIDIA driver

When an x86_64 system has an NVIDIA GPU (including hybrid laptops) and
`akmod-nvidia` is not installed yet, every profile asks:

```text
Install the proprietary NVIDIA driver (akmod-nvidia)? [y/N]
```

The default answer keeps the open-source Nouveau driver. Accepting it enables
RPM Fusion free and nonfree, installs `akmod-nvidia`, `xorg-x11-drv-nvidia`,
`xorg-x11-drv-nvidia-cuda`, `nvidia-settings`, and `kernel-devel`, and builds
the kernel module for the running kernel with `akmods`. akmods, the Fedora
equivalent of DKMS, rebuilds the module for each new kernel. The RPM Fusion
driver package itself adds the kernel arguments that disable Nouveau. Reboot
before using the driver.

With Secure Boot enabled, the unsigned module does not load until its akmods
key is enrolled. The installer prints the enrollment commands but never enrolls
a key itself.

Unattended installs skip the driver unless `--install-nvidia` or
`DWM_INSTALL_NVIDIA=true` is provided; `--skip-nvidia` suppresses the prompt:

```bash
./install.sh --non-interactive --yes --profile recommended --install-nvidia
```

### Graphical login at boot

A display manager such as LightDM starts at boot only when the default systemd
target is `graphical.target`. Fedora Server and other minimal installs boot to
`multi-user.target`, so an enabled LightDM stays stopped and the session must be
started from a TTY with `startx`. When the installer finds an enabled display
manager and a non-graphical default target, it asks:

```text
Start the graphical login (lightdm) at boot? [Y/n]
```

Accepting runs `sudo systemctl set-default graphical.target`, which takes
effect at the next boot; the installer prints the command that restores the
previous target. Unattended installs leave the target unchanged unless
`--enable-graphical-login` or `DWM_GRAPHICAL_LOGIN=true` is provided, and
`--skip-graphical-login` keeps the current target without asking. To change it
manually:

```bash
sudo systemctl set-default graphical.target   # start the display manager at boot
sudo systemctl set-default multi-user.target  # boot to a TTY and use startx
```

Herdr is skipped for every profile unless `--install-herdr` or
`DWM_INSTALL_HERDR=true` is provided. Its published Linux binaries support
x86_64 and aarch64. Installation alone does not change the terminal default;
set `DWM_HERDR=1` and run `dwm-terminal` to enter the optional workspace.
Herdr can also be installed or repaired separately:

```bash
install-herdr
install-herdr --force
```

Upgrades preserve an existing `hotkeys.toml`. If an earlier installer seeded
its `terminal` variable to `dwm-terminal`, set it to `alacritty` to adopt the
current direct-terminal default. The installer does not overwrite that
user-owned choice.

## Source Updates and Recovery

Settings > System now offers **Desktop updates** above Fedora updates. It checks
official `main`, detects stale managed files, and installs a confirmed update
with progress and recovery records. Existing installations use the source
procedure below once to install that support. See
[Desktop updates and recovery](https://github.com/Dexmodzz/KinetixOS/blob/main/docs/DESKTOP-UPDATES.md) for the update
contract, restart behavior, and interrupted-operation recovery.

Before a source update, save the current checkout and user configuration. Run
this from the checkout as your regular user in Bash, with desktop settings
closed so they cannot change during the backup. Use a terminal in the desktop
session so its effective XDG roots are recorded:

```bash
repo_dir=$(pwd -P)
backup_dir=$(mktemp -d "$HOME/kinetixos-backup.XXXXXX") || exit 1
chmod 700 "$backup_dir" || exit 1
tar -C "$repo_dir" -cpf "$backup_dir/source.tar" . || exit 1
state_home=${XDG_STATE_HOME:-$HOME/.local/state}
case "$state_home" in /*) ;; *) state_home=$HOME/.local/state ;; esac
printf 'export XDG_CONFIG_HOME=%q\nexport XDG_DATA_HOME=%q\nexport XDG_STATE_HOME=%q\n' \
    "${XDG_CONFIG_HOME:-$HOME/.config}" "${XDG_DATA_HOME:-$HOME/.local/share}" "$state_home" \
    >"$backup_dir/xdg.env"
python3 - "$backup_dir/theme-paths.nul" "$repo_dir/config.h" "${XDG_CONFIG_HOME:-$HOME/.config}" \
    "$HOME/.xinitrc" "$HOME/.gtkrc-2.0" "${XDG_DATA_HOME:-$HOME/.local/share}/applications" \
    >"$backup_dir/user-paths.nul" <<'PYTHON' || exit 1
import os
import sys

def archive_paths(roots):
    pending = [os.path.abspath(p) for p in roots if os.path.lexists(p)]
    seen = set()
    while pending:
        original = pending.pop()
        # Retain a final symlink as an entry and archive its writable target.
        path = os.path.join(os.path.realpath(os.path.dirname(original)), os.path.basename(original))
        if path in seen:
            continue
        seen.add(path)
        if os.path.islink(path):
            target = os.path.realpath(path)
            if not os.path.exists(target) or not os.access(target, os.W_OK):
                sys.exit("Back up this missing or read-only link target separately: " + path)
            pending.append(target)
        elif os.path.isdir(path):
            pending.extend(entry.path for entry in os.scandir(path))
    return seen

def manifest(paths):
    return b"".join(os.fsencode(p.lstrip("/")) + b"\0" for p in sorted(paths))

config_root = sys.argv[3]
theme_roots = [os.path.join(config_root, name) for name in
               ("alacritty", "kitty", "dwmterm", "gtk-3.0", "gtk-4.0", "qt5ct", "qt6ct")]
theme_paths = archive_paths(theme_roots + [sys.argv[5]])
managed_shell = os.path.realpath(os.path.join(config_root, "quickshell"))
if any(os.path.commonpath([path, managed_shell]) == managed_shell for path in theme_paths):
    sys.exit("A theme path targets managed Quickshell; back it up separately before updating")
with open(sys.argv[1], "wb") as output:
    output.write(manifest(theme_paths))
sys.stdout.buffer.write(manifest(archive_paths(sys.argv[2:])))
PYTHON
tar -C / --null --no-recursion -cpf "$backup_dir/user.tar" \
    -T "$backup_dir/user-paths.nul" || exit 1
tar -C / --null --no-recursion -cpf "$backup_dir/themes.tar" \
    -T "$backup_dir/theme-paths.nul" || exit 1
printf 'Recovery backup: %s\n' "$backup_dir"
```

The source archive includes your `config.h` and Git state. Keep the backup
private: application configuration can contain credentials. This backs up
source and configuration, not Fedora packages or all personal data. The user
archive records the effective XDG paths, symlink layout, and the contents of
referenced writable targets, including dotfiles outside the checkout. A missing
or read-only link target stops the recipe; resolve it or back it up separately
before updating. Keep the XDG parent-directory layout unchanged during recovery. The separate
`themes.tar` archive captures existing GTK2, GTK3/4, Qt5/6, Dwmterm, Alacritty, and Kitty
configuration and writable symlink targets for selective post-install restoration.
It does not include the managed Quickshell tree. Theme preferences held by running
services or D-Bus are outside this file backup; close the session as instructed.

For a clean tracked checkout, update and synchronize the installed files:

```bash
git status --short
git pull --ff-only || exit 1
./install.sh --non-interactive --yes --profile recommended || exit 1
./scripts/dev-sync-install.sh
```

Resolve local source changes before pulling. The installer preserves existing
user TOML files, `config.h`, and `.xinitrc`. It reapplies theme integration
keys in GTK/Qt and terminal configuration while preserving unrelated values. It
replaces the managed Quickshell directory to match the installed helpers.
Log out and select dwm again, then run:

```bash
./scripts/dev-sync-install.sh --check
dwm-diagnostics
```

If an update is interrupted, retain its log and rerun the same installer and
synchronization commands after fixing the reported cause. Do not interrupt an
active RPM transaction as a recovery technique. If the desktop is unusable,
switch to a TTY with Ctrl+Alt+F3 and log in as the same user.

To restore a backup, set `backup_dir` to the exact path printed above. Close the
desktop session first. The following restores the saved configuration and link targets over their
recorded paths and builds the saved source in a separate directory, leaving the
failed checkout available for inspection:

```bash
test -f "$backup_dir/source.tar" && test -f "$backup_dir/user.tar" \
    && test -f "$backup_dir/themes.tar" || exit 1
restore_dir=$(mktemp -d "$HOME/kinetixos-restored.XXXXXX") || exit 1
tar -C "$restore_dir" -xpf "$backup_dir/source.tar" || exit 1
tar -C / --keep-directory-symlink -xpf "$backup_dir/user.tar" || exit 1
source "$backup_dir/xdg.env"
cd "$restore_dir" || exit 1
./install.sh --non-interactive --yes --profile recommended || exit 1
./scripts/dev-sync-install.sh || exit 1
# Keep the next startup's automatic theme apply from rewriting restored files.
# This uses the same source-hash suppression as Settings theme rollback.
state_home=${XDG_STATE_HOME:-$HOME/.local/state}
case "$state_home" in /*) ;; *) state_home=$HOME/.local/state ;; esac
appearance_state=$state_home/kinetixos/appearance
mkdir -p -- "$appearance_state" || exit 1
chmod 700 -- "$appearance_state" || exit 1
theme_hash=$(sha256sum -- "$XDG_CONFIG_HOME/kinetixos/themes.toml") || exit 1
suppression=$(umask 077; mktemp "$appearance_state/.integration-suppress.XXXXXX") || exit 1
printf '%s\n' "${theme_hash%% *}" >"$suppression" || exit 1
mv -f -- "$suppression" "$appearance_state/integration-suppress" || exit 1
# Reapply saved files after installation; managed Quickshell is excluded.
tar -C / --keep-directory-symlink -xpf "$backup_dir/themes.tar" || exit 1
```

Log in again and run `./scripts/dev-sync-install.sh --check` from the restored
checkout. The suppression marker prevents automatic integration-file writes
while `themes.toml` has the restored hash, including on first login; it does not
freeze dwm's runtime theme. Selecting a theme in Settings, changing the theme
source, or manually running `theme-apply.sh` can replace the restored integration
values again. To explicitly resume automatic convergence without changing the
source, remove `$appearance_state/integration-suppress` (reconstruct that path
from the recovery block in a new shell). Keep both directories until runtime
verification passes. This procedure does not downgrade RPMs, remove files created after the backup, or
undo external service and firmware changes. Package update recovery is a
separate operation in Settings; follow its recorded transaction guidance.

## Starting dwm

**Display manager** (SDDM, GDM, LightDM): log out and select **dwm** from the session list.

**startx:**
```bash
startx
```

The provided `.xinitrc` disables screen blanking, starts the configured Quickshell panel, and runs dwm.

With LightDM, a connected external monitor is the only, primary display from
the login screen onward, so a laptop can stay closed and work as a desktop. The
lid switch suspends the laptop only when no external monitor is connected.

When the interactive installer runs inside an active X11 session, it offers
the `dwm-display-setup` wizard after installation. The wizard previews the
chosen resolution and multi-monitor layout, then installs a backed-up Xorg
fragment. Installations run from a TTY or in non-interactive mode defer this
step; after the first X11 login, run:

```bash
dwm-display-setup
```

### Display and input helpers (advanced)

Settings uses these command-line providers; you normally do not run them by
hand. The display provider's actions are:

```text
dwm-settings-display discover
dwm-settings-display watch
dwm-settings-display save NAME SPEC...
dwm-settings-display preview TOKEN SECONDS SPEC...
dwm-settings-display preview-profile TOKEN SECONDS NAME
dwm-settings-display keep TOKEN [NAME]
dwm-settings-display revert TOKEN
dwm-settings-display preview-status [TOKEN]
dwm-settings-display install-profile NAME
dwm-settings-display rollback-system
```

Discovery and live previews require `xrandr`, and the hotplug watch requires
`udevadm`. Persistent install and rollback additionally require `pkexec` plus
the root-owned helper installed at `${PREFIX}/libexec/kinetixos/`. Profiles are
stored under
`${XDG_CONFIG_HOME:-$HOME/.config}/kinetixos/display-profiles/`. No move is
needed for profiles created by `dwm-display-profile`, which uses the same
directory. If `DWM_DISPLAY_PROFILE_DIR` previously pointed elsewhere, either
keep that environment override or move those `.conf` files into the default
directory before using Settings.

The input provider exposes the corresponding session actions:

```text
dwm-settings-input discover
dwm-settings-input watch
dwm-settings-input watch-apply
dwm-settings-input apply-saved
dwm-settings-input preview TOKEN SECONDS DEVICE SETTING VALUE
dwm-settings-input keep TOKEN
dwm-settings-input revert TOKEN
dwm-settings-input preview-status [TOKEN]
dwm-settings-input reset DEVICE SETTING
```

Input discovery and per-device actions require `xinput`; keyboard layout and
modifier operations also require `setxkbmap`; session-wide XKB accessibility
controls require `xkbset`; stable hardware identity and hotplug watching use
`udevadm`, and the session watcher uses `flock` from `util-linux` to prevent
duplicate replay workers. Kept values default to
`${XDG_CONFIG_HOME:-$HOME/.config}/kinetixos/input-settings.conf`. Set
`DWM_INPUT_SETTINGS_FILE` to use a different file. The normal session startup
invokes `apply-saved` idempotently and runs `watch-apply` to debounce input
hotplug events before replaying saved values for returning devices.

## Minimal Session Profile

The minimal supported profile is useful for lean Fedora systems, recovery
sessions, and minimal Fedora qualification. It keeps only:

- an X11 server and either a display-manager session or `startx`
- D-Bus session support
- `dwm`
- Alacritty as the default terminal, with `dwm-terminal` available to delegated
  tools that require fallback selection
- required X11 helpers used by core startup and display commands, such as
  `xrandr`, `xset`, and `xsetroot`

Quickshell, Picom, Feh, Dex, a polkit agent, screenshot tools, wallpapers, tray
utilities, and audio or brightness helpers are optional in this profile.
Missing optional components should appear as degraded features in
`dwm-diagnostics`, not as session-fatal failures.

For `startx`, a minimal `.xinitrc` can be:

```sh
#!/bin/sh
xset s off
xset -dpms
xsetroot -cursor_name left_ptr
exec dbus-run-session dwm
```

If the login path already creates a user D-Bus session, use `exec dwm`
instead of wrapping it with `dbus-run-session`.

After installation, verify the profile with:

```bash
dwm-diagnostics
dwm-terminal --print-command
```

`dwm-diagnostics` must report zero required failures before treating the
minimal profile as ready. Optional degraded features can remain unresolved.
The default binding opens Alacritty directly. A plain `dwm-terminal` also opens
the selected emulator directly unless `DWM_HERDR=1` explicitly enables Herdr.
Commands such as `dwm-terminal -e sh -c 'command'` always bypass Herdr.

### Flatpak prerequisites

Recommended and full installs install the Fedora Flatpak package before
configuring the official Flathub remote for the target user. Gear Lever
setup verifies the remote matching an existing app, or prepares the user remote
before a new installation. Flatpak apps already installed system-wide keep
using the existing system remote. Repeated
setup preserves existing apps and remotes; an unreadable, disabled, or conflicting
Flathub remote stops dependent installs with an error.

After resolving a setup failure, retry `scripts/install-gearlever` from the
source checkout. To prepare the user remote independently, run
`scripts/dwm-flatpak-setup --user`. If Flatpak is missing, rerun
`./install.sh --profile recommended` first.
