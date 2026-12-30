# Vendored: valinet/nbt-aacp

The NBT installer and its payload, bundled so the app can install over SSH itself.

- **Version:** 2026.12.29.204-ba7d80a2
- **Source:** https://github.com/valinet/nbt-aacp/releases/tag/v2026.12.29.204-ba7d80a2
- **File:** NBT-AndroidAuto-Installer-2026.12.29.204-ba7d80a2-python.zip
- **SHA-256:** 39930cc61608b120c5967b394827887e1929fde4cd4f87cc621fdc9e3943ccbf

## Licenses

This folder is **not** under the app's MIT license. It is valinet's work:

- Most files: **PolyForm Noncommercial License 1.0.0** (`LICENSE`)
- GPLv3 parts (see `NOTICE.md`, and `nbt_ssh_unlock.py` per `NOTICE-ssh-unlock.md`): **GNU GPL v3** (`LICENSE-GPL-3.0.txt`)

Because this is bundled, **the built app is for noncommercial use** and its binary carries these licenses.
The corresponding source for the GPLv3 parts is the release above.

## Updating

Run `python tools/update_vendored_nbt.py <tag>` (for example `v2026.12.30.210-8335a3a7`).
It downloads that release's `-python.zip`, checks the SHA-256 against GitHub, and replaces this folder.
