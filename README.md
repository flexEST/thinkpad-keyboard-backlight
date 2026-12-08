# ThinkPad Keyboard Backlight

Two small Python scripts for a compatible Windows ThinkPad: blink the keyboard backlight for a demo, or set its brightness manually. No pip packages are needed.

## Setup

1. Use Python 3.9+ on Windows and a ThinkPad with a working keyboard backlight. On a supported T470, first confirm that Fn+Space can change the brightness.
2. From the upstream [`kb_light` release 1.0.0.1](https://github.com/valinet/kb_light/releases/tag/1.0.0.1), choose the **`kb_light_ibmpmdrv`** package. It needs the Lenovo Power Management Driver referenced in the [upstream documentation](https://github.com/valinet/kb_light#readme).
3. Extract **`kb_light.exe`** next to the scripts, or point either script to a trusted copy using `--exe "C:\Path To\kb_light.exe"`. The executable is **not included**. You don't need the upstream background service or installer to use these scripts.

## Blink

```powershell
python keyboard_light.py
python keyboard_light.py --times 3 --delay 0.5
```

The default is five high/off cycles, one second per state. The script reads the initial level first and attempts to restore it on completion, failure, or Ctrl+C. If the initial query fails, it makes no changes. A forced process kill or driver failure can prevent restoration.

## Manual control

```powershell
python keyboard_manual.py status
python keyboard_manual.py off
python keyboard_manual.py low
python keyboard_manual.py high
```

The upstream executable accepts `0`, `1`, and `2` for brightness. Its `?` command reports the level via the **exit code**, not stdout. If the executable is missing or the driver fails, check the extracted filename, the selected release variant, and whether the backlight works normally in Windows. If you need to recover after a forced kill, use Fn+Space or the manual script.

## Tests

`python -m unittest -v` uses mocked executable calls and needs no ThinkPad. It tests call order, restoration, invalid inputs, timeouts, and the manual console commands. These tests don't exercise the Windows driver or validate other ThinkPad models.

Credit: [valinet/kb_light](https://github.com/valinet/kb_light) provides the separate backlight executable.
