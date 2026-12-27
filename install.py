"""Install WeaveOS into a Fedora Plasma user session, or restore its snapshot."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
CONFIG = HOME / ".config"
DATA = HOME / ".local/share"
BIN = HOME / ".local/bin"
STATE = HOME / ".local/state/weaveos"
BACKUP = STATE / "before"
MANIFEST = BACKUP / "state.json"
SYSTEM = ("systemctl", "--user")
SHELL = "plasma-plasmashell.service"
UNITS = ("timewall.service", "weave-icons.path", "weave-icons.timer")
DESK = ("qdbus-qt6", "org.kde.KWin", "/VirtualDesktopManager",
        "org.kde.KWin.VirtualDesktopManager")
SETTINGS = ("kdeglobals", "kdedefaults", "plasmarc", "plasmashellrc", "kwinrc",
            "kcminputrc", "kscreenlockerrc", "plasma-org.kde.plasma.desktop-appletsrc",
            "ksplashrc", "gtk-3.0/settings.ini", "gtk-4.0/settings.ini",
            "gtk-3.0/colors.css", "gtk-4.0/colors.css", "xsettingsd/xsettingsd.conf")


def run(*args, check=True):
    return subprocess.run(args, check=check, text=True, stdout=subprocess.PIPE).stdout.strip()


def desk(key):
    return int(run(*DESK[:-1], DESK[-1]+"."+key))


def desktops():
    result = run("busctl", "--user", "--json=short", "get-property", *DESK[1:], "desktops")
    return [row[1] for row in json.loads(result)["data"]]


def resources():
    for pattern in ("icons/Moga-*", "plasma/desktoptheme/Edna*",
                    "plasma/look-and-feel/WeaveOS*", "plasma/wallpapers/*/metadata.json"):
        for src in ROOT.glob(pattern):
            if src.name == "metadata.json":
                src = src.parent
            yield src, DATA / src.relative_to(ROOT)
    for src in (ROOT / "systemd").glob("weave-icons.*"):
        yield src, CONFIG / "systemd/user" / src.name
    yield ROOT / "systemd/timewall.service", CONFIG / "systemd/user/timewall.service"
    yield ROOT / "wallpapers/desert-sands", DATA / "timewall/desert-sands"
    for name in ("set-active-blur-wallpaper", "solar_wallpaper.py", "weave-icons"):
        yield ROOT / "bin" / name, BIN / name


def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.is_symlink():
        dest.symlink_to(src.readlink())
    elif src.is_dir():
        shutil.copytree(src, dest, symlinks=True)
    else:
        shutil.copy2(src, dest)


def remove(path):
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def rtc_mode(adjtime=Path("/etc/adjtime")):
    """Return the configured hardware-clock mode, not the desktop time zone."""
    try:
        with adjtime.open("rb") as stream:
            stream.readline()
            stream.readline()
            mode = stream.readline().strip()
        if mode in (b"LOCAL", b"UTC"):
            return mode.decode("ascii")
    except OSError:
        pass
    try:
        result = subprocess.run(
            ["timedatectl", "show", "--property=LocalRTC", "--value"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            check=True, timeout=2,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return {b"yes": "LOCAL", b"no": "UTC"}.get(result.stdout.strip())


def report_rtc(*, explicit=False):
    mode = rtc_mode()
    if mode == "LOCAL":
        print("WeaveOS: аппаратные часы работают по местному времени (LOCAL). "
              "На некоторых системах после сна время может сдвинуться на разницу с UTC. "
              "Настройки часов не изменены. Подробнее: "
              "https://github.com/shishkin-github/weaveos/blob/main/docs/INSTALL.md#часы-после-сна",
              file=sys.stderr)
    elif explicit:
        print("Аппаратные часы: UTC" if mode == "UTC" else
              "Режим аппаратных часов определить не удалось")


def preflight():
    if os.getuid() == 0 or "KDE" not in os.getenv("XDG_CURRENT_DESKTOP", ""):
        sys.exit("Run from your KDE session without sudo.")
    for var, path in (("XDG_CONFIG_HOME", CONFIG), ("XDG_DATA_HOME", DATA),
                      ("XDG_STATE_HOME", STATE.parent)):
        if Path(os.environ.get(var) or path) != path:
            sys.exit(f"Non-default {var} is not supported.")
    for cmd in ("qdbus-qt6", "kwriteconfig6", "plasma-apply-lookandfeel",
                "kbuildsycoca6", "busctl", "gsettings"):
        if not shutil.which(cmd):
            sys.exit(f"Missing {cmd}. See docs/INSTALL.md.")
    run(*SYSTEM, "is-active", SHELL)
    run("qdbus-qt6", "org.kde.plasmashell", "/PlasmaShell")
    run(sys.executable, ROOT/"bin/solar_wallpaper.py", "--check-location")
    run(sys.executable, "-c", 'import cairo,gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk')


def snapshot(files):
    info = {"files": [str(p.relative_to(HOME)) for p in files],
            "desktops": desktops(), "rows": desk("rows"), "units": {}, "gtk": {}}
    for unit in UNITS:
        info["units"][unit] = [run(*SYSTEM, action, unit, check=False) == value
                               for action, value in (("is-enabled", "enabled"), ("is-active", "active"))]
    for key in ("color-scheme", "icon-theme", "gtk-theme", "cursor-theme"):
        info["gtk"][key] = run("gsettings", "get", "org.gnome.desktop.interface", key)
    with tempfile.TemporaryDirectory(dir=STATE) as temp:
        staged = Path(temp) / "before"
        staged.mkdir(mode=0o700)
        for path in files:
            if path.exists() or path.is_symlink():
                copy(path, staged/path.relative_to(HOME))
        shutil.copyfile(__file__, STATE/"rollback.py")
        (staged / "state.json").write_text(json.dumps(info))
        staged.rename(BACKUP)


def stop():
    for unit in (*UNITS, "weave-icons.service"):
        if run(*SYSTEM, "is-active", unit, check=False) in ("active", "activating", "reloading"):
            run(*SYSTEM, "stop", unit)


def rollback():
    if not MANIFEST.exists():
        sys.exit("No WeaveOS snapshot found.")
    info = json.loads(MANIFEST.read_text())
    stop()
    run(*SYSTEM, "disable", *UNITS, check=False)
    if (STATE/"launchers.json").exists():
        run(sys.executable, STATE/"restore-icons.py", "--restore")
    run(*SYSTEM, "stop", SHELL)
    try:
        if len(info["desktops"]) == 1:
            for uuid in reversed(info.get("added", [])):
                if uuid in desktops():
                    run(*DESK[:-1], DESK[-1]+".removeDesktop", uuid)
            run("busctl", "--user", "set-property", *DESK[1:], "rows", "u", str(info["rows"]))
        for rel in info["files"]:
            src, dst = BACKUP / rel, HOME / rel
            remove(dst)
            if src.exists() or src.is_symlink():
                copy(src, dst)
        for key, value in info["gtk"].items():
            run("gsettings", "set", "org.gnome.desktop.interface", key, value)
        run(*SYSTEM, "daemon-reload")
        run("kbuildsycoca6", "--noincremental")
        run("qdbus-qt6", "org.kde.KWin", "/KWin", "reconfigure")
    finally:
        run(*SYSTEM, "start", SHELL)
    for unit, (enabled, active) in info["units"].items():
        if enabled:
            run(*SYSTEM, "enable", unit)
        if active:
            run(*SYSTEM, "start", unit)
    BACKUP.rename(STATE / f"restored-{time.time_ns()}")
    print("Previous Plasma profile restored. Sign out and back in to refresh open applications.")


def install():
    preflight()
    report_rtc()
    first = not MANIFEST.exists()
    assets = list(resources())
    if first:
        paths = [dest for _, dest in assets] + [CONFIG / f for f in SETTINGS]
        paths += [DATA/"timewall/current", DATA/"icons/WeaveOS-Light", DATA/"icons/WeaveOS-Dark"]
        snapshot(paths)
    try:
        stop()
        for src, dst in assets:
            remove(dst)
            copy(src, dst)
        shutil.copyfile(BIN/"weave-icons", STATE/"restore-icons.py")
        run(*SYSTEM, "daemon-reload")
        print(run(BIN/"weave-icons"))
        if first:
            run("plasma-apply-lookandfeel", "--apply", "WeaveOS | Light", "--resetLayout")
        try:
            run(ROOT/"bin/configure-plasma")
        finally:
            if first:
                info = json.loads(MANIFEST.read_text())
                info["added"] = [uid for uid in desktops() if uid not in info["desktops"]]
                pending = MANIFEST.with_suffix(".tmp")
                pending.write_text(json.dumps(info))
                pending.replace(MANIFEST)
        run(sys.executable, BIN/"solar_wallpaper.py", "--once")
        run(*SYSTEM, "enable", "--now", *UNITS)
        print("WeaveOS installed. Restore with: python3 ~/.local/state/weaveos/rollback.py")
    except (Exception, KeyboardInterrupt):
        print("Installation failed. Restoring snapshot.", file=sys.stderr)
        rollback()
        raise


if __name__ == "__main__":
    if sys.argv[1:] == ["--check-rtc"]:
        report_rtc(explicit=True)
        sys.exit(0)  # Read-only: do not create installer state or acquire its lock.
    STATE.mkdir(parents=True, mode=0o700, exist_ok=True)
    with (STATE/"install.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if Path(__file__).name == "rollback.py" or sys.argv[1:] == ["--rollback"]:
            rollback()
        elif len(sys.argv) == 1:
            install()
        else:
            sys.exit("Usage: python3 install.py [--check-rtc | --rollback]")
