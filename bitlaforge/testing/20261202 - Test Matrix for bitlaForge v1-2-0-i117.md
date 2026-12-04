# Test Matrix for bitlaForge v1.2.0 — issue #117 (saved setups, one key)

*Built Wed 12/02/2026 on the fix day (D-340), on the local branch `fix/bitlaforge-115-116-117` (commit a1c699d). Nothing is pushed until Javier tests tonight. §1 is Claude's; §2 is Javier's; §3 is the checkers'. The same branch carries #115 and #116, each with its own sheet.*

**The fault ([#117](https://github.com/jetomev/forge-suite/issues/117)):** bitlaForge held one set of settings. Mining to a second pool or wallet meant retyping everything, each time.

**The fix:** **U** opens your saved setups. *Keep the saved settings as a setup…* names what you have now (pool, wallet, worker name, cores, priority). Picking a setup puts its values in the form and opens the usual review; it is written only when you press Save, with a backup first, like any save. Settings shows which setup is in use. A saved setup can't be removed from inside the app yet (a name can be reused to replace it).

## §1 · Claude, before handing over

| # | Check | Expected | Result | Notes |
|---|---|---|---|---|
| 1.1 | All of bitlaForge's automatic tests | none fail, none lost | **PASS** | run by Claude Wed 12/02/2026 10:33 AM: 103 passed (90 before, 13 new), 0 warnings |
| 1.2 | Keep, change, switch back: reviewed, backed up, your notes in the file kept | 3 backups; "in use" right each time | **PASS** | |
| 1.3 | Unsaved changes stop a switch | nothing staged | **PASS** | |
| 1.4 | Cancelling the switch's review writes nothing | file unchanged, no backup | **PASS** | |
| 1.5 | The tests catch a missing guard | a test fails | **PASS** | removed the unsaved-changes guard on purpose: its test failed; put back |
| 1.6 | Readable on a plain text console | every character drawable | **PASS** | console preview of the list and the review |
| 1.7 | Nothing on main, nothing pushed | local branch only | **PASS** | |

## §2 · Javier

How it goes: copy the line into your terminal, press Enter, look, and mark the row yourself: **Pass**, **Fail** or **Not sure**. Nothing to paste back. Row 2.1 opens your installed bitlaForge only to look at its keys list (it changes nothing); from 2.2 on it's a test copy on throwaway settings, with a stand-in miner that mines nothing. Claude walked 2.2 to 2.10 on Wed 12/02/2026 by 10:55 AM.

| # | Step | Line to copy | You should see | Pass / Fail / Not sure | Notes |
|---|---|---|---|---|---|
| 2.1 | **The old fault:** open your installed bitlaForge, press **?**, read the list, then Esc and **Q** (Enter if asked) | `bitlaforge` | the keys list has no **U** line: there was no way to keep or switch setups | Pass | 1.1.1, as installed |
| 2.2 | Start the test copy | `bash ~/Programs/forge-suite/bitlaforge/scripts/try-115-117.sh` | the Dashboard; top right says "stand-in, mines nothing" | Pass | |
| 2.3 | Press **2** (Settings) | (keys, in bitlaForge) | under "Pool & wallet": "No saved setups yet: U keeps these settings under a name." | Pass | |
| 2.4 | Press **U**, then Enter on "Keep the saved settings as a setup…", type `Home`, Enter | (keys) | "Review before keeping "Home"", listing pool, wallet, worker name, cores and priority | Pass | |
| 2.5 | Press **K** | (keys) | "Kept as Home"; Settings says "Setup in use: Home - U switches" | Pass | |
| 2.6 | Change the cores: **↓** once (Miner), **Tab** (into "Cores to use"), **Backspace**, type `1`, **Tab**, then **S** and **S** again | (keys) | "Saved." | Pass | Tab out of the number box first: inside it, S types a letter |
| 2.7 | Press **1** then **2**, then **↑** once (Pool & wallet) | (keys) | "1 saved setup, none matches the saved settings - U switches" | Pass | |
| 2.8 | Press **U**, then **Enter** on "Home" | (keys) | "Review before switching to Home", showing Cores to use 1 of 16 → 2 of 16 | Pass | |
| 2.9 | Press **S** | (keys) | "Saved."; Settings says "Setup in use: Home - U switches" again | Pass | |
| 2.10 | Press **Q** (Enter if asked) | (keys) | bitlaForge closes; the terminal's last line says "backups made: 3" | Pass | one per write |

## §3 · Checkers (Sam, Legolas)

| # | Check | Expected | Result | Notes |
|---|---|---|---|---|
| 3.1 | Sam: the change does what #117 asks, nothing more | named setups, one in use, switched from Settings with one key, each switch reviewed and backed up | | no "remove a setup" yet: a name can be replaced, or the lines removed by hand |
| 3.2 | Legolas: every row in §2 is one plain step, its line or keys, one thing he sees | a row about the old fault; nothing sends, pays or deletes | | |

## Handoff notes (Claude's, not for the rows)

- Same test copy and launcher as #115's sheet. Setups live in the settings file as `[setups.Name]`.
- U works from any page, like M; inside a text field it types a "u", as S does.
