# The system on the bar (CPU, graphics card, temperature, memory, disks)

**What it does:** five small pieces on the bar — the **processor**, the **graphics card**, the
**temperature**, the **memory** and the **system disk** — each an icon and a number, in the bar's icon colour whatever the number (Javier, 2026-12-10:
only the bell and the clipboard change colour). The temperature shows the processor's; its pop-up
shows every part, and the pop-ups colour what is busy, full or hot.

## How to use it

- **Click a piece**: its own pop-up under the bar, in your theme's look. The numbers move while it's
  open, and each graph shows the **last three minutes**.
  - **Processor:** how busy, every thread as a small bar, its speed, temperature, load and how long
    the computer has been on, and the busiest apps right now.
  - **Graphics card:** how busy, its own memory, temperature, power, fan and speed, and the apps
    using it.
  - **Temperature:** every sensor in plain words — the processor, the graphics card, each drive, the
    memory sticks, the board, inside the case — each with a bar up to its own "hot" mark, and every
    fan.
  - **Memory:** in use, cache (memory the computer gives back the moment an app needs it) and free,
    the swap (memory kept on the disk), and the apps holding the most.
  - **Disks:** each disk in plain words (System, Boot, a USB drive by its name) and how much is free.
    **Click one** to open it; **Eject** on a USB drive, **Mount** on one plugged in but not mounted
    (see *USB drives*); **Free up space** opens nogForge. The disk piece turns blue while a USB
    drive is mounted.
- **Right click** the processor or memory: **btop**, every program, in the terminal.
- **Esc**, a click outside, or the same piece again closes it; another piece swaps it.

## Good to know

- The graphics card piece hides on a computer without a card it can read (NVIDIA through its
  driver's `nvidia-smi`, AMD on its own).
- The readings come from the system itself: nothing to install, nothing to set up.
