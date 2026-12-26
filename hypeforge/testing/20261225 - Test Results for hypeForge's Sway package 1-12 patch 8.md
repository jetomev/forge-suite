# Test Results — hypeForge's Sway package 1.12 with all 8 patches (2026-12-25)

*`sway-hypeforge` 1.12-1 rebuilt with patches 1 to 8 (the 10-30 test had 5). Run by Claude: the hidden benches on the
desktop, the install and the logins in the `kognog-hypeforge` VM (snapshot before: `sway-pkg-8-before`).*

What changed in the recipe: the package now carries only the four programs and the licence. The first build of the day
also held the wallpapers and shell completions, which are the system Sway's.

| # | Case | Expected | Result |
|---|---|---|---|
| 1 | `makepkg -Cf`, Sway's signature checked, 8 patches | builds | ✅ 13 seconds |
| 2 | `titlebar-bench.py --ours` on the packaged Sway | all pass | ✅ 41/41 |
| 3 | `titlebar-paint-bench.py` on the packaged Sway | all pass | ✅ 2/2 |
| 4 | `winkey-bench.py` on the packaged Sway | all pass | ✅ 8/8 |
| 5 | VM: the old package out, the new one in with `nog install` (nog 2.0.0) | 0 altered files | ✅ 12 files, 0 altered, same program as the one benched |
| 6 | VM: a real login after it | `/opt/sway-hypeforge/bin/sway`, no fallback flag, the bar up | ✅ |
| 7 | VM: the package taken out, login | the home-folder build | ✅ |
| 8 | VM: the package back in, login | `/opt/…` again | ✅ |
| 9 | Javier's desktop: install, log out, log in | the package's Sway, buttons and windows as before | ✅ installed 2026-12-25 13:05 (12 files, 0 altered, the tested program); login 19:10 after a reboot runs `/opt/sway-hypeforge/bin/sway`, 3 screens, the bar up, no Sway or bar errors in the log. Javier: "all seems to be working well" (buttons, double click and Win key not reported one by one) |

Benches 2 to 4 ran before the wallpapers were trimmed; the program itself is byte for byte the same in both builds.
The VM has wlroots 0.20.2 and the desktop 0.20.3; it runs on both. The hold (`sway=1:1.12`) was proven on 10-30 and
its line has not changed, so it was not run again.
