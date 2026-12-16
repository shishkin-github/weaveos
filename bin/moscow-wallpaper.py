from calendar import isleap
from datetime import datetime
from math import acos, cos, degrees, pi, radians, sin
from pathlib import Path
import subprocess
import time
from zoneinfo import ZoneInfo

MOSCOW = ZoneInfo("Europe/Moscow")
HOME = Path.home()


def schedule(day):
    # NOAA solar equations at local noon, Moscow city centre.
    g = 2*pi*(day.timetuple().tm_yday - 1)/(365 + isleap(day.year))
    equation = 229.18*(0.000075 + 0.001868*cos(g) - 0.032077*sin(g)
                       - 0.014615*cos(2*g) - 0.040849*sin(2*g))
    decl = (0.006918 - 0.399912*cos(g) + 0.070257*sin(g)
            - 0.006758*cos(2*g) + 0.000907*sin(2*g)
            - 0.002697*cos(3*g) + 0.00148*sin(3*g))
    lat = radians(55.7558)
    noon = 720 - 4*37.6173 - equation + 180  # MSK (UTC+3)

    def half_day(altitude):
        angle = (sin(radians(altitude)) - sin(lat)*sin(decl))/(cos(lat)*cos(decl))
        return 4*degrees(acos(angle))

    daylight = half_day(-0.833)
    twilight = half_day(-6)
    return [(0, 5), (noon - twilight, 0), (noon - daylight, 2),
            (noon - daylight/2, 3), (noon + half_day(4), 4),
            (noon + twilight, 5)]


def frame(now):
    minute = now.hour*60 + now.minute + now.second/60
    return max(pair for pair in schedule(now.date()) if pair[0] <= minute)[1]


if __name__ == "__main__":
    previous = None
    while True:
        current = frame(datetime.now(MOSCOW))
        if current != previous:
            image = HOME / ".local/share/timewall/desert-sands" / f"{current}.png"
            subprocess.run([HOME / ".local/bin/set-active-blur-wallpaper", image], check=True)
            print(f"Desert Sands: {image.name}", flush=True)
            previous = current
        time.sleep(60)
