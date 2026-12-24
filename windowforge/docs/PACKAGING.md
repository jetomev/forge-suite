# windowForge — what the package needs

*Measured from the code on 2026-12-24. `tests/test_needs.py` reads every import and fails when one isn't listed
here, so this page can't fall behind the code. Arch's `base` packages are on every Arch install and aren't listed.*

## Needs (the recipe's `depends`)

| Package | What uses it | Module / program |
|---|---|---|
| python | everything | — |
| python-textual | the app's screens | textual |
| python-rich | tables and text | rich |
| python-forgekit (>= 0.10.0) | the Forge look, `--hypeforge` | forgekit |

## Optional (`optdepends`)

| Package | What uses it | Module / program |
|---|---|---|
| sway | the desktop it is made for; `swaymsg` tells it which monitors there are | (program) |

hypeForge does the work (`hypeforge-layout`, `hypeforge-placement`). It has no package yet, so the recipe can't name
it: windowForge looks for it in `~/Programs/forge-suite/hypeforge`, then `/usr/share/hypeforge`. Without it, windowForge
still edits the settings, and says that nothing could be switched or reloaded.

## Tests

`python3 -m unittest discover -s tests -t .` needs nothing more. Three tests check windowForge against hypeForge's own
code; they run in the repository and are skipped in the release tarball, which holds only this folder.
