"""Read or set a compatible ThinkPad's keyboard brightness."""
import argparse
from pathlib import Path
import sys

from keyboard_light import DEFAULT_EXE, LEVELS, set_light, status


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["status", *LEVELS])
    parser.add_argument("--exe", type=Path, default=DEFAULT_EXE)
    args = parser.parse_args(argv)
    try:
        if args.command == "status":
            level = status(args.exe)
            print(next(name for name, number in LEVELS.items() if number == level))
        else:
            set_light(args.exe, LEVELS[args.command])
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
