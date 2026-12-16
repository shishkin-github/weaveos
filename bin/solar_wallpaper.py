"""Select a Desert Sands frame from local solar time and altitude."""
import configparser
import os
import re
import subprocess
import time
import sys
from calendar import isleap
from datetime import datetime, timezone
from math import acos, asin, cos, degrees, pi, radians, sin
from pathlib import Path

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
DATA = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share")) / "timewall"


def zone_coordinates(zone):
    """IANA representative point for a zone, in ISO 6709 compact notation."""
    for line in Path("/usr/share/zoneinfo/zone.tab").read_text().splitlines():
        if line.startswith("#") or not line:
            continue
        _, point, name, *_ = line.split("\t")
        if name == zone:
            values = []
            for sign, digits in re.findall(r"([+-])(\d+)", point):
                n = len(values) + 2
                value = int(digits[:n]) + int(digits[n:n+2])/60 + int(digits[n+2:] or 0)/3600
                values.append(-value if sign == "-" else value)
            return tuple(values)
    raise ValueError(f"No coordinates for {zone}. Set a manual location in KDE.")


def location():
    settings = configparser.ConfigParser(interpolation=None)
    settings.read(CONFIG / "knighttimerc")
    if not settings.getboolean("Location", "Automatic", fallback=True):
        return (settings.getfloat("Location", "Latitude", fallback=0),
                settings.getfloat("Location", "Longitude", fallback=0))
    zone = Path("/etc/localtime").resolve()
    if not zone.is_relative_to("/usr/share/zoneinfo"):
        raise ValueError("Set a manual location in KDE or link /etc/localtime to zoneinfo.")
    return zone_coordinates(str(zone.relative_to("/usr/share/zoneinfo")))


def frame(now, latitude, longitude):
    # NOAA solar equations. UTC and longitude avoid DST and date-line discontinuities.
    utc = now.astimezone(timezone.utc)
    minutes = utc.hour*60 + utc.minute + utc.second/60
    g = 2*pi*(utc.timetuple().tm_yday - 1 + minutes/1440 - .5)/(365 + isleap(utc.year))
    equation = 229.18*(0.000075 + 0.001868*cos(g) - 0.032077*sin(g)
                       - 0.014615*cos(2*g) - 0.040849*sin(2*g))
    decl = (0.006918 - 0.399912*cos(g) + 0.070257*sin(g)
            - 0.006758*cos(2*g) + 0.000907*sin(2*g)
            - 0.002697*cos(3*g) + 0.00148*sin(3*g))
    lat = radians(latitude)
    angle = radians(((minutes + equation + 4*longitude) % 1440)/4 - 180)
    a, b = sin(lat)*sin(decl), cos(lat)*cos(decl)
    altitude = degrees(asin(max(-1, min(1, a + b*cos(angle)))))
    if altitude < -6:
        return 5
    if angle >= 0:
        return 4 if altitude < 4 else 3
    if altitude < -0.833:
        return 0
    # Clamp for polar days with no sunrise and for the poles themselves.
    sunrise = acos(max(-1, min(1, (sin(radians(-.833)) - a)/max(b, 1e-12))))
    return 2 if angle < -sunrise/2 else 3


def publish(image):
    subprocess.run([HOME / ".local/bin/set-active-blur-wallpaper", image], check=True)
    # The lock screen watches file names, including while the session is locked.
    folder = DATA / "current"
    folder.mkdir(exist_ok=True)
    target = folder / image.name
    if not target.is_symlink() or target.readlink() != image:
        tmp = folder / ".next"
        tmp.unlink(missing_ok=True)
        tmp.symlink_to(image)
        tmp.replace(target)
    for old in folder.glob("[0-5].png"):
        if old != target and old.is_symlink():
            old.unlink()


if __name__ == "__main__":
    if sys.argv[1:] == ["--check-location"]:
        location()
        sys.exit(0)
    previous = None
    while True:
        current = frame(datetime.now(timezone.utc), *location())
        if current != previous:
            image = DATA / "desert-sands" / f"{current}.png"
            publish(image)
            print(f"Desert Sands: {image.name}", flush=True)
            previous = current
        if sys.argv[1:] == ["--once"]:
            break
        time.sleep(60)
