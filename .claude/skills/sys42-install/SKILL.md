---
name: sys42-install
description: >
  Install a released Systems42 Starter Kit into an empty or existing Git
  repository. Use when asked to install Systems42 from GitHub Releases.
  This skill verifies the installer and Starter Kit ZIP before running them.
argument-hint: "[target repository] [release tag]"
---

# Install Systems42 from a release

1. Confirm the exact target Git root. Keep the whole path, including any spaces. Ask for a release tag only
   if the user wants a specific release. The default is the latest stable release.
2. Run the bundled `install_release.py` from this skill's own directory with
   the chosen repository as the target:

   ```text
   python3 "<skill-directory>/install_release.py" --target "<repository>" [--release <tag>]
   ```

   On Windows use `py -3` or `python` for Python 3.12 or newer. The helper
   resolves one release and verifies both downloads against its SHA-256
   checksums before it runs the installer. If it reports a checksum failure
   or installation conflict, show the error and stop.
3. After successful installation, tell the user to start a new agent
   session in the target project and run `sys42-bootstrap` there. Bootstrap
   uses PyYAML.
