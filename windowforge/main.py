#!/usr/bin/env python3
"""windowForge — run with `python main.py`, or `windowforge` once installed.

    windowforge              the app: Mode, Floating, Tiling
    windowforge --hypeforge  the same, as a page of hypeForge Settings (no Quit)
"""

import sys

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a.lower() != "--hypeforge"]
    if args in (["-h"], ["--help"]):
        print(__doc__.strip())
        sys.exit(0)
    if args:
        sys.exit(__doc__.strip())
    from windowforge.app import main
    sys.exit(main())
