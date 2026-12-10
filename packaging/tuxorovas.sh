#!/usr/bin/python3
"""Launcher installed as /usr/games/tuxorovas (and /usr/bin/tuxorovas) by the Debian package."""
import sys

sys.path.insert(0, "/usr/share/tuxorovas")

from tuxorovas.app import main  # noqa: E402

sys.exit(main())
