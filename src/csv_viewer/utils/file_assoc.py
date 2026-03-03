"""Windows file-association helpers for CSV Viewer."""

import sys

PROG_ID = "CSVViewer.csv"
PROG_DESC = "CSV Viewer"


def get_exe_path() -> str | None:
    """Return the executable path when running as a PyInstaller bundle, else None."""
    if getattr(sys, "frozen", False):
        return sys.executable
    return None


def set_default_csv_viewer(exe_path: str) -> None:
    """Register CSV Viewer as the default handler for .csv files (per-user)."""
    import ctypes
    import winreg

    # .csv → ProgID
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\.csv") as key:
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, PROG_ID)

    # ProgID description
    with winreg.CreateKey(
        winreg.HKEY_CURRENT_USER, rf"Software\Classes\{PROG_ID}"
    ) as key:
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, PROG_DESC)

    # shell\open\command
    command = f'"{exe_path}" "%1"'
    with winreg.CreateKey(
        winreg.HKEY_CURRENT_USER, rf"Software\Classes\{PROG_ID}\shell\open\command"
    ) as key:
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command)

    # Notify Explorer that file associations changed
    SHCNE_ASSOCCHANGED = 0x08000000
    SHCNF_IDLIST = 0x0000
    ctypes.windll.shell32.SHChangeNotify(SHCNE_ASSOCCHANGED, SHCNF_IDLIST, None, None)


def is_default_csv_viewer(exe_path: str) -> bool:
    """Check whether CSV Viewer is already the default handler for .csv files."""
    import winreg

    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, r"Software\Classes\.csv"
        ) as key:
            prog_id, _ = winreg.QueryValueEx(key, "")
            if prog_id != PROG_ID:
                return False

        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, rf"Software\Classes\{PROG_ID}\shell\open\command"
        ) as key:
            command, _ = winreg.QueryValueEx(key, "")
            return exe_path.lower() in command.lower()
    except OSError:
        return False
