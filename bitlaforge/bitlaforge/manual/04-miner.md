# Miner

Settings ▸ **Miner**.

bitlaForge mines **Bitcoin only** (the sha256d method). Other coins' methods aren't offered.

## Cores to use

How many processor cores mine. The presets are one, a quarter, half, all but one, and all. **All but one** is the default: the computer stays responsive for everything else.

## Priority

- **Gentle**: every other program goes first. The computer feels the same while mining; the miner gets what's left. Recommended.
- **Normal**: the miner competes equally with your programs. A little faster, and you may feel it.

## Start again if it stops

Off by default. Sometimes the miner stops by itself (the Log shows its last words). With this on, bitlaForge starts it again after 30 seconds, **at most 3 times**; then it stays stopped and says so, since a miner that keeps stopping needs you to look. While it waits, the Dashboard says *Starting again shortly* and **M** calls it off.

It only ever restarts mining **you** started: stopping it yourself, quitting, or a start that fails ends it. Pressing **M** to start again resets the count.

Changes to these apply the next time mining starts. When you save while mining, the review says so.
