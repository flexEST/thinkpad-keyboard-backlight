"""Blink a compatible ThinkPad keyboard and restore its original brightness."""
import argparse
import math
from pathlib import Path
import subprocess
import sys
import time


DEFAULT_EXE = Path(__file__).resolve().with_name("kb_light.exe")
LEVELS = {"off": 0, "low": 1, "high": 2}


def command(exe: Path, argument: str) -> int:
    exe = exe.resolve()
    if exe.suffix.lower() != ".exe" or not exe.is_file():
        raise RuntimeError(f"Expected the upstream kb_light.exe at {exe}")
    try:
        return subprocess.run(
            [str(exe), argument], check=False, shell=False, timeout=10
        ).returncode
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Cannot run {exe.name}: {exc}") from exc


def status(exe: Path) -> int:
    level = command(exe, "?")
    if level not in LEVELS.values():
        raise RuntimeError(f"Brightness query returned unexpected code {level}")
    return level


def set_light(exe: Path, level: int) -> None:
    if level not in LEVELS.values():
        raise ValueError("Brightness must be 0, 1, or 2")
    result = command(exe, str(level))
    if result != 0:
        raise RuntimeError(f"Setting brightness {level} failed (exit {result})")


def blink(exe: Path, times: int = 5, delay: float = 1.0) -> None:
    if not 1 <= times <= 100 or not math.isfinite(delay) or not 0.1 <= delay <= 60:
        raise ValueError("Use 1–100 blinks and 0.1–60 seconds per step")
    original = status(exe)
    try:
        for _ in range(times):
            set_light(exe, LEVELS["high"])
            time.sleep(delay)
            set_light(exe, LEVELS["off"])
            time.sleep(delay)
    finally:
        set_light(exe, original)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=DEFAULT_EXE)
    parser.add_argument("--times", type=int, default=5)
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds per state")
    args = parser.parse_args(argv)
    try:
        blink(args.exe, args.times, args.delay)
    except KeyboardInterrupt:
        print("Stopped.", file=sys.stderr)
        return 130
    except (RuntimeError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
