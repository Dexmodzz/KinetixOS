# kinetixos-ai-skills RPM

Sample package for shipping the KinetixOS agent skills on their own, so they
can be updated with dnf without updating the whole desktop.

- Installs to `/usr/share/kinetixos/agents/skills/`.
- `dwm-agent link-skills` (run by `make install-user` and `dwm-agent setup`)
  links each skill into `~/.agents/skills`, preferring this system copy over
  the copy in `~/.local/share/kinetixos/config/agents/skills`. Codex,
  OpenCode and Gemini CLI read skills from there.
- After installing or removing the package, the links are switched the next
  time `dwm-agent` opens an agent, or right away with `dwm-agent link-skills`.
- The package never writes to home directories. Only links already targeting one of the
  two managed skill trees are retargeted; custom folders and links are preserved.

Build locally (needs `rpm-build`; validate with `rpmlint`):

    packaging/rpm/build.sh [output-dir]

The output directory receives the noarch RPM, source RPM and source archive.
Keep these generated files out of commits. No repository is enabled by the
build or by desktop installation.

## COPR

1. Publish a release tarball that contains `skills/`, `LICENSE` and
   `README.md` under `kinetixos-ai-skills-<version>/` (what `build.sh` builds),
   and point `Source0` at its URL.
2. `copr-cli create kinetixos --chroot fedora-45-x86_64`
3. `copr-cli build kinetixos release/kinetixos-ai-skills-<version>-1.fc45.src.rpm`
4. Users: `sudo dnf copr enable <owner>/kinetixos && sudo dnf install kinetixos-ai-skills`
