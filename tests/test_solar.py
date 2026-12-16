import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import solar_wallpaper as solar


class SolarTests(unittest.TestCase):
    def test_locations(self):
        for zone, lat, lon in [("Asia/Tokyo", 35.654, 139.744),
                               ("America/New_York", 40.714, -74.006),
                               ("Australia/Sydney", -33.867, 151.217)]:
            actual = solar.zone_coordinates(zone)
            self.assertAlmostEqual(actual[0], lat, delta=.1)
            self.assertAlmostEqual(actual[1], lon, delta=.1)

    def test_manual_location(self):
        with tempfile.TemporaryDirectory() as root, patch.object(solar, "CONFIG", Path(root)):
            (Path(root) / "knighttimerc").write_text("[Location]\nAutomatic=false\nLatitude=-34.6\nLongitude=-58.4\n")
            self.assertEqual(solar.location(), (-34.6, -58.4))

    def test_sun_and_time_zones(self):
        noon = datetime(2028, 2, 29, 12, tzinfo=timezone.utc)
        self.assertEqual(solar.frame(noon, 0, 0), 3)
        self.assertEqual(solar.frame(noon, 0, 180), 5)
        for hour in range(24):
            now = noon + timedelta(hours=hour)
            self.assertEqual(solar.frame(now, 45, -70),
                             solar.frame(now.astimezone(ZoneInfo("Asia/Kathmandu")), 45, -70))

    def test_phases_and_polar_extremes(self):
        start = datetime(2027, 6, 21, tzinfo=timezone.utc)
        frames = [solar.frame(start + timedelta(minutes=m), 51.5, 0) for m in range(1440)]
        self.assertEqual(list(dict.fromkeys(frames)), [5, 0, 2, 3, 4])
        self.assertEqual(solar.frame(start, -90, 0), 5)
        self.assertEqual(solar.frame(start + timedelta(hours=12), 90, 0), 3)

    def test_publish_keeps_one_link(self):
        with tempfile.TemporaryDirectory() as root, patch.object(solar, "DATA", Path(root)), \
                patch.object(solar.subprocess, "run") as call:
            for index in (5, 5, 0, 2, 3, 4, 5):
                image = Path(root) / f"{index}.png"
                image.touch()
                solar.publish(image)
                self.assertEqual(call.call_args.args[0][-1], image)
                links = list((Path(root) / "current").iterdir())
                self.assertEqual([link.resolve() for link in links], [image])


if __name__ == "__main__":
    unittest.main()
