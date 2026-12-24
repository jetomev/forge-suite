# windowForge v1.0.0 — Test Matrix (24 Dec 2026)

In the test VM (`scripts/vm-run.sh`) unless it says "desktop". Results: the file next to this one.

| # | Area | Do | Expect |
|---|---|---|---|
| 1 | Automated | `python3 -m unittest discover -s tests -t .` | all pass, no warnings; from the app's folder alone, the 3 that need hypeForge's code are skipped |
| 2 | Mode | tiling, then floating | hypeForge switches at once, both ways |
| 3 | Floating | step 48, snap off | written, the mode kept, hypeForge reads them at once |
| 4 | Tiling | Whole screen, Below, Top right, Save | the order saved; nothing left unsaved |
| 5 | Saved for real | open three windows | each opens in its saved spot |
| 6 | Title bar | double click, again; middle click | maximizes, goes back; tucks nothing away in floating mode |
| 7 | Desktop: Tiling | hypeForge Settings → Windows → Tiling: set an order, Save | easy to work out; the order is in the file |
| 8 | Desktop: real windows | open windows after row 7 | each opens in its saved spot |
| 9 | Desktop: installed package | `nog install` the built package; `windowforge` | starts; says 1.0.0 |
| 10 | Text console | a tty, `windowforge` | readable; edits the settings for the next login |
