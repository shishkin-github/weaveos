from pathlib import Path
import runpy
import tempfile
import unittest


icons = runpy.run_path(str(Path(__file__).resolve().parents[1] / "bin/weave-icons"))
Pixbuf = icons["GdkPixbuf"].Pixbuf


class IconTests(unittest.TestCase):
    def test_visible_bounds(self):
        for size, w, h in ((16, 16, 16), (48, 30, 30), (256, 200, 80),
                           (512, 96, 192), (512, 512, 512)):
            with self.subTest(size=size, w=w, h=h), tempfile.TemporaryDirectory() as tmp:
                pix = Pixbuf.new(icons["GdkPixbuf"].Colorspace.RGB, True, 8, size, size)
                pix.fill(0)
                pix.new_subpixbuf(0, 0, w, h).fill(0xff0000ff)
                path = Path(tmp) / "icon.png"
                path.write_bytes(icons["render"](pix))
                output = Pixbuf.new_from_file(str(path))
                self.assertEqual((output.get_width(), output.get_height()), (256, 256))
                alpha = output.get_pixels()[3::4]
                xy = [divmod(i, 256) for i, a in enumerate(alpha) if a >= 48]
                ys, xs = zip(*xy)
                for values, length in ((xs, w), (ys, h)):
                    self.assertAlmostEqual(max(values) + 1 - min(values),
                                           224*length/max(w, h), delta=1)
                    self.assertAlmostEqual(max(values) + min(values), 255, delta=1)
                if w == h:
                    self.assertEqual(alpha[16*256 + 16], 0)

    def test_only_main_icon_is_replaced(self):
        original = b"[Desktop Entry]\nIcon=/app/logo.png\n[Desktop Action New]\nIcon=new\n"
        change = icons["set_icon"]
        updated = change(original, b"/app/logo.png", b"weave-test")
        self.assertIn(b"Icon=weave-test\n", updated)
        self.assertEqual(change(updated, b"weave-test", b"/app/logo.png"), original)

    def test_empty_icon(self):
        pix = Pixbuf.new(icons["GdkPixbuf"].Colorspace.RGB, True, 8, 24, 24)
        pix.fill(0)
        self.assertIsNone(icons["render"](pix))
if __name__ == "__main__":
    unittest.main()
