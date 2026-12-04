# Test Matrix for bitlaForge v1.2.0 — issue #116 (start again if it stops)

*Built Wed 12/02/2026 on the fix day (D-340), on the local branch `fix/bitlaforge-115-116-117` (commit a1c699d). Nothing is pushed until Javier tests tonight. §1 is Claude's; §2 is Javier's; §3 is the checkers'. The same branch carries #115 and #117, each with its own sheet.*

**The fault ([#116](https://github.com/jetomev/forge-suite/issues/116)):** when the miner stopped by itself, bitlaForge said so and recorded it, but it stayed stopped until you came back and pressed M.

**The fix:** a new switch, Settings ▸ Miner ▸ **Start again if it stops**, off unless you turn it on. With it on, a session *you* started that stops by itself is started again after 30 seconds, at most 3 times; then it stays stopped and says so. While it waits, M calls it off. Stopping it yourself or quitting is never undone.

## §1 · Claude, before handing over

| # | Check | Expected | Result | Notes |
|---|---|---|---|---|
| 1.1 | All of bitlaForge's automatic tests | none fail, none lost | **PASS** | run by Claude Wed 12/02/2026 10:33 AM: 103 passed (90 before, 13 new), 0 warnings; no miner left running after |
| 1.2 | Switch off (the default): stays stopped | 1 session, 0 restarts | **PASS** | stand-in miner that dies after 0.4 s |
| 1.3 | Switch on: 1 start + 3 restarts, then stops for good | 4 sessions, never 5 | **PASS** | |
| 1.4 | M while a restart waits calls it off | nothing starts | **PASS** | |
| 1.5 | Stopped by you, or bitlaForge closed while waiting | never restarted | **PASS** | two tests |
| 1.6 | The tests catch a broken limit | a test fails | **PASS** | broke the limit on purpose (4 restarts allowed): the limit test failed; put back |
| 1.7 | Readable on a plain text console | every character drawable | **PASS** | console preview of the Miner page and the Dashboard |
| 1.8 | A real miner that crashes on real hardware | restarts as above | **CANNOT TEST**: mining is only ever Javier's choice; the stand-in plays the crash |
| 1.9 | Nothing on main, nothing pushed | local branch only | **PASS** | |

## §2 · Javier

How it goes: copy the line into your terminal, press Enter, look, and mark the row yourself: **Pass**, **Fail** or **Not sure**. Nothing to paste back. The line runs a test copy on throwaway settings, with a stand-in miner that mines nothing and **stops by itself after 8 seconds**, every time. Rows 2.2 to 2.7 are keys inside bitlaForge; Claude walked them on Wed 12/02/2026 by 11:00 AM. The whole sheet takes about 5 minutes.

| # | Step | Line to copy | You should see | Pass / Fail / Not sure | Notes |
|---|---|---|---|---|---|
| 2.1 | Start the test copy, with the stopping miner | `bash ~/Programs/forge-suite/bitlaforge/scripts/try-115-117.sh stops` | the Dashboard; top right says "stand-in, mines nothing" | Pass | |
| 2.2 | **The old fault:** press **M**, wait 10 seconds | (keys, in bitlaForge) | "The miner stopped by itself"; the Dashboard says Not mining, and it stays that way | Pass | the switch is off, as it is for everyone until they turn it on |
| 2.3 | Turn it on: press **2** (Settings), **↓** once (Miner), **Tab** 3 times ("Start again if it stops" is lit), **Space**, then **S** and **S** again | (keys) | the switch says On; after the second S, "Saved." | Pass | the first S opens the review, the second saves |
| 2.4 | Press **1** (Dashboard), then **M**, and wait 10 seconds | (keys) | "Starting it again in 30 seconds (1 of 3)"; the Mining box says "Starting again shortly (restart 1 of 3); M calls it off." | Pass | |
| 2.5 | Wait 30 seconds | (wait) | it is mining again by itself, and 8 seconds later stops again: "(2 of 3)" | Pass | keep watching: the mining shows for only 8 seconds |
| 2.6 | Press **M** while it says "Starting again shortly" | (keys) | the "Starting again shortly" line goes away and nothing starts | Pass | M calls it off |
| 2.7 | Press **M** to start, wait about 2½ minutes without touching anything, then press **3** (Log) | (keys, then wait) | the Dashboard ends at Not mining with no "Starting again" line; the Log says "not started again: it already stopped by itself 3 times" | Pass | after 3 restarts it stays stopped |
| 2.8 | Press **Q** (Enter if asked) | (keys) | bitlaForge closes; the terminal's last lines say "Miners still running: 0" | Pass | |

## §3 · Checkers (Sam, Legolas)

| # | Check | Expected | Result | Notes |
|---|---|---|---|---|
| 3.1 | Sam: the change does what #116 asks, nothing more | opt-in, with a limit, only sessions the user started | | limit 3, wait 30 s |
| 3.2 | Legolas: every row in §2 is one plain step, its line or keys, one thing he sees | a row about the old fault; nothing sends, pays or deletes | | the stand-in mines nothing |

## Handoff notes (Claude's, not for the rows)

- Same test copy and launcher as #115's sheet: `bitlaforge/logs/test-copies/115-117/`, log `bitlaforge/logs/try-115-117-latest.log`.
- The 30-second wait and the limit of 3 are fixed, not settings; changeable later if Javier wants.
