# Windows Setup

How to install and run the project on Windows, and what had to change to make it work.

## Requirements

- Python 3.11 (the project does not support 3.12 or later)
- A Bluetooth LE adapter, turned on
- Git, because one dependency is installed from GitHub
- Poetry, or [uv](https://docs.astral.sh/uv/) to run Poetry without installing it

## Installation

From the project folder, in PowerShell:

```powershell
# With Poetry installed
poetry env use 3.11
poetry install --extras all

# Or with uv, without installing Poetry
uvx poetry env use (python -c "import sys; print(sys.executable)")
uvx poetry install --extras all
```

The `uvx` commands expect `python` to be Python 3.11. Both options create the environment in `.venv`.

Activate it and check that Bluetooth works:

```powershell
.\.venv\Scripts\Activate.ps1
ifit scan
```

See the [User Guide](USER_GUIDE.md) for the other commands.

## What works on Windows

Verified against real iFit treadmill hardware over BLE:

- `ifit scan` — finds the device and its BLE code
- `ifit info` and `ifit info -v` — connect and read equipment metadata, characteristics,
  capabilities and current values (no activation code needed)
- `ifit monitor` — connects and streams live values
- `ifit activate` — finds a working activation code by trying the known codes
- `ifit set` — with a valid code: changes incline, and starts, stops (pause) and sets the speed of the
  belt (see [Controlling the equipment](USER_GUIDE.md#controlling-the-equipment))

The FTMS relay (`ifit relay`) loads and advertises on Windows, but has only been exercised with a
simulated treadmill, not a real one or a real app such as Zwift.

## Running the commands on Windows

A few Windows-specific behaviors are worth knowing:

- **Leave a gap between connections.** Windows caches the GATT connection to a device. If a command
  is force-killed instead of exiting cleanly (for example, killing `monitor` rather than pressing
  Ctrl+C), Windows can hold a stale handle and the next connect will stall for roughly 20–30 seconds
  until it clears. Let commands finish or stop them with Ctrl+C.
- **`monitor` output is buffered when redirected.** Run `monitor` directly in a terminal and it updates
  live. If you pipe or redirect it to a file, Python block-buffers its output, so rows can take a long
  time to appear. Use `python -u -m ifit monitor ...` to force unbuffered output in that case.

## What was changed for Windows

### Missing `pysetupdi` dependency

`bless`, which provides the FTMS relay server, imports `pysetupdi` on Windows. That package is only on
GitHub and is missing from the `bless` metadata on PyPI, so the relay reported "FTMS server not
available" even with the server extra installed.

`pyproject.toml` now includes it in the `server` and `all` extras, for Windows only and pinned to a
commit.

### Bluetooth adapter rename

The relay asked `bless` to advertise under a custom name. On Windows this renames the system Bluetooth
adapter, which writes to `HKEY_LOCAL_MACHINE` (needs administrator rights) and restarts the radio,
disconnecting other Bluetooth devices.

The relay no longer does this on Windows. As a result, `ifit relay --name` does not change the
advertised name: look for the PC name in Zwift or other apps. `ifit relay` prints it at startup.

### Redirected output

Commands such as `ifit scan > devices.txt` failed with `UnicodeEncodeError`, because redirected output
used a legacy code page that cannot represent `✓` and `✗`. The CLI now always writes UTF-8.

### Fixes found while testing on Windows (all platforms)

These are not Windows-specific, but were found during Windows testing:

- **Truncated activation code.** The activation-code interceptor dropped the final BLE chunk of the
  captured message, so the code came back short. It now reassembles the whole message.
- **`monitor` Incline column.** The default `monitor` view showed `N/A` for incline because it looked
  up the reading by the column header (`Incline`) instead of the requested characteristic
  (`CurrentIncline`). It now reads the correct value.

## Known limitations

- **`ifit discover-activation` is not implemented on Windows.** The brute-force `ifit activate` is the
  supported way to find a code on Windows. Note that the error the command prints — that Windows cannot
  advertise a service UUID and manufacturer data at the same time — is overstated: on tested hardware
  Windows can run a GATT server and a manufacturer-data advertisement together. The real gaps are that
  the `bless` WinRT backend has no hook to attach manufacturer data (unlike its Linux and macOS
  backends), and that setting a custom advertised name renames the system adapter (see above). Making
  it work would mean adding a Windows advertiser and testing whether the iFit app accepts the resulting
  advertisement; this has not been done. Until then, use `ifit activate`, or run discovery on Linux or
  macOS.
- The relay has been tested on Windows with a simulated treadmill only, not with real equipment or
  Zwift.
- The scripts in `scripts/*.sh` need a Bash shell, such as Git Bash, and `poetry` on the `PATH`.
