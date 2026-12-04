# Test Matrix for bitlaForge v1.2.0 — issue #115 (check the pool on save)

*Built Wed 12/02/2026 on the fix day (D-340), on the local branch `fix/bitlaforge-115-116-117` (commit a1c699d; with F-1 fixed, a6549a5). Nothing is pushed until Javier's pass. §1 is Claude's; §2 is Javier's; §3 is the checkers'. The same branch carries #116 and #117, each with its own sheet.*

**The fault ([#115](https://github.com/jetomev/forge-suite/issues/115)):** a pool address that can't be reached was only noticed once mining started: the Dashboard then said *can't reach the pool*, and the miner kept retrying every 30 seconds.

**The fix:** a new switch, Settings ▸ Safety ▸ **Check the pool on save**, off unless you turn it on. When you turn it on, or save a different pool while it's on, bitlaForge opens one connection to it (nothing is sent) and the review says whether it answered. If it didn't, you can still save.

## §1 · Claude, before handing over

| # | Check | Expected | Result | Notes |
|---|---|---|---|---|
| 1.1 | All of bitlaForge's automatic tests | none fail, none lost | **PASS** | run by Claude Wed 12/02/2026 10:33 AM: 103 passed (90 before, 13 new), 0 warnings |
| 1.2 | With the switch off, saving a new pool contacts nothing | no connection | **PASS** | test counts connections on a stand-in pool: 0 |
| 1.3 | With it on, exactly one connection, and the review says so | 1 connection, "answered" | **PASS** | same test, switch on |
| 1.4 | A pool that doesn't answer can still be saved | saved, the reason shown | **PASS** | "nothing is listening on port …" |
| 1.5 | The tests catch the fault when the switch is ignored | a test fails | **PASS** | broke it on purpose: "off, no connection" failed; put back |
| 1.6 | Readable on a plain text console (Ctrl+Alt+F3) | every character drawable | **PASS** | forgekit's console preview of the Safety page |
| 1.7 | Nothing is sent to the pool when checked | a connection only | **CANNOT TEST** by eye: the code opens and closes the connection without writing; on Claude's word: Claude read the code, which opens and closes the connection without writing anything |
| 1.8 | Nothing on main, nothing pushed | local branch only | **PASS** | `fix/bitlaforge-115-116-117` |
| 1.9 | After F-1's fix: all automatic tests | none fail, none lost | **PASS** | Fri 12/04/2026: 104 passed (103 before, 1 new); the new one fails without the fix |

## §2 · Javier

How it goes: copy the line into your terminal, press Enter, look, and mark the row yourself: **Pass**, **Fail** or **Not sure**. Nothing to paste back to anyone. The line runs a test copy of bitlaForge on throwaway settings (your real ones in `~/.config/bitlaforge` are never touched), with a stand-in miner that mines nothing and a stand-in pool on this computer. Rows 2.2 to 2.5 are keys inside bitlaForge; Claude walked every one on Wed 12/02/2026 by 10:43 AM.

| # | Step | Line to copy | You should see | Pass / Fail / Not sure | Notes |
|---|---|---|---|---|---|
| 2.1 | Start the test copy | `bash ~/Programs/forge-suite/bitlaforge/scripts/try-115-117.sh` | bitlaForge's Dashboard; the top right says "stand-in, mines nothing" | Pass | |
| 2.2 | **The old fault:** press **2** (Settings), **Tab** (the Pool list), **Enter**, **↑** (Other…, the last one), **Enter**, type `127.0.0.1:1`, **Enter**, then **S** | (keys, in bitlaForge) | "Review before saving" lists the new pool and says nothing about whether it answers: with the check off, a wrong pool still gets through, as before | Pass | Fri 12/04/2026 6:23 PM: "As expected" |
| 2.3 | Press **Esc** (don't save), **1** then **2** (back to the list on the left), **↓** twice (Safety), **Tab** 4 times ("Check the pool on save" is lit), **Space**, then **S** | (keys) | the review lists two changes and says "The pool didn't answer: 127.0.0.1 answered, but nothing is listening on port 1. You can still save" | Fail | yes, it really says both "didn't answer" and "answered": the computer answered, nothing on it was listening. That wording is what you should see |
| 2.4 | Press **Esc**, **1** then **2**, **↑** twice (Pool & wallet), **Tab**, **Enter**, **↑** (Other…), **Enter**, type `127.0.0.1:23333`, **Enter**, then **S** | (keys) | "Checking that 127.0.0.1:23333 answers…", then the review says "The pool answered just now (one connection, nothing sent)" | Fail | 23333 is the stand-in pool the line started |
| 2.5 | Press **S** to save, then **Q** (Enter if asked) | (keys) | "Saved."; bitlaForge closes; the terminal's last lines say "Miners still running: 0" | Pass | |
| 2.6 | **Retest of F-1:** start it with a pool that doesn't answer already saved, then press **2**, **↓** twice, **Tab** 4 times, **Space**, **S** | `bash ~/Programs/forge-suite/bitlaforge/scripts/try-115-117.sh badpool` | "Review before saving", under "What happens", line 3: "The pool didn't answer" | Pass | Fri 12/04/2026 6:15 PM: "all messages appear properly this time. I saw them, failed, and passed.... all good!" Covers 2.3 and 2.4 too. Run again at 6:19 PM, see the note below |

**Javier, Fri 12/04/2026 (2.3 and 2.4):** "I never saw any of the messages saying The pool didn't answer or did answer". He saved 4 times; the switch was not on in any of the saved settings, and why is unknown. Claude's replay of the same keys on that copy did show the message.

**F-1 (found by Claude in that replay, fixed in a6549a5):** with a bad pool already saved, turning the switch on checked nothing. It now checks the saved pool. Claude saw the message through the real launcher on the new copy, in a pretend terminal, Fri 12/04/2026 6:11 PM.

**Settled, Fri 12/04/2026:** in the retest run (6:13 to 6:15 PM) he saved 3 times, each a change of pool, and the switch was off in all three. With it off the review shows no pool message, so any he saw were in reviews he cancelled, or were something else. Claude's replays keep the switch when it's saved. He ran it again, 6:19 to 6:23 PM ("2. As expected. 3. Ok. 4. Yes. 5. Done"): 4 saves, the switch on in every one, with the bad pool and with the stand-in pool that answers. Passed.

## §3 · Checkers (Sam, Legolas)

| # | Check | Expected | Result | Notes |
|---|---|---|---|---|
| 3.1 | Sam: the change does what #115 asks, nothing more | optional (off by default), says it contacts the pool, catches a wrong address at save | | 'nothing is sent' is on Claude's word (row 1.7) |
| 3.2 | Legolas: every row in §2 is one plain step, its line or keys, one thing he sees | a row about the old fault; nothing sends, pays or deletes | | the stand-in pool is on this computer; no internet used |

## Handoff notes (Claude's, not for the rows)

- The test copy is `bitlaforge/logs/test-copies/115-117/` (commit a6549a5 since Fri 12/04/2026, file `COMMIT`; a1c699d is kept beside it); it doesn't change if the branch moves. The launcher logs to `bitlaforge/logs/try-115-117-latest.log`, ending with the test settings file.
- The version on screen still says 1.1.1: the number moves at release, after his pass.
