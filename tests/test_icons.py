from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch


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

class WaylandAliasTests(unittest.TestCase):
    def entry(self, extra=""):
        glib = icons["GLib"]
        entry = glib.KeyFile.new()
        data = ("[Desktop Entry]\nType=Application\nName=Test\nExec=/usr/bin/true %U\n"
                "Icon=/app/logo.png\nMimeType=x-scheme-handler/test;\nDBusActivatable=true\n"
                + extra)
        entry.load_from_bytes(glib.Bytes.new(data.encode()), glib.KeyFileFlags.NONE)
        return entry

    def test_my_wallet_uses_app_id_and_real_icon_without_menu_duplicate(self):
        aliases = {}
        icons["register_wayland_alias"](aliases, self.entry(), "my-wallet.desktop", "/app/logo.png")
        self.assertEqual(list(aliases), ["mytonwallet.desktop"])
        entry = icons["GLib"].KeyFile.new()
        entry.load_from_bytes(icons["GLib"].Bytes.new(aliases["mytonwallet.desktop"][0]),
                              icons["GLib"].KeyFileFlags.NONE)
        group = "Desktop Entry"
        self.assertEqual(entry.get_string(group, "Icon"), "/app/logo.png")
        self.assertEqual(entry.get_string(group, "Exec"), "/usr/bin/true %U")
        self.assertTrue(entry.get_boolean(group, "NoDisplay"))
        self.assertFalse(entry.get_boolean(group, "DBusActivatable"))
        self.assertNotIn("MimeType", entry.get_keys(group)[0])

    def test_explicit_alias_only_for_valid_different_id(self):
        alias = icons["wayland_alias_id"]
        self.assertIsNone(alias(self.entry(), "unrelated.desktop"))
        self.assertIsNone(alias(self.entry("X-WeaveOS-WaylandAppId=../bad\n"), "other.desktop"))
        self.assertIsNone(alias(self.entry("X-WeaveOS-WaylandAppId=Example\n"), "example.desktop"))
        self.assertEqual(alias(self.entry("X-WeaveOS-WaylandAppId=io.example.App\n"),
                               "other.desktop"), "io.example.App.desktop")

    def test_published_class_can_match_other_apps_but_not_shared_names(self):
        alias = icons["wayland_alias_id"]
        self.assertEqual(alias(self.entry("StartupWMClass=MyEditor\n"),
                               "io.example.Editor.desktop"), "MyEditor.desktop")
        self.assertIsNone(alias(self.entry("StartupWMClass=electron\n"), "other.desktop"))
        self.assertIsNone(alias(self.entry("StartupWMClass=My Editor\n"), "other.desktop"))
        self.assertEqual(alias(self.entry("StartupWMClass=LegacyApp\n"
                                         "X-WeaveOS-WaylandAppId=io.example.New\n"),
                               "other.desktop"), "io.example.New.desktop")

    def test_idempotence_cleanup_and_user_edit(self):
        sync = icons["sync_wayland_aliases"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            apps = root / "applications"
            dest = apps / "mytonwallet.desktop"
            with patch.dict(sync.__globals__, APPS=apps, STATE=root / "launchers.json"):
                with patch.object(icons["Gio"].AppInfo, "get_all", return_value=[]):
                    with patch.object(icons["GLib"], "get_system_data_dirs", return_value=[]):
                        self.assertTrue(sync({dest.name: [b"generated"]}))
                        self.assertFalse(sync({dest.name: [b"generated"]}))
                        self.assertTrue(sync({}))
                        self.assertFalse(dest.exists())
                        self.assertTrue(sync({dest.name: [b"generated"]}))
                        dest.write_bytes(b"edited")
                        self.assertFalse(sync({dest.name: [b"new"]}))
                        self.assertFalse(sync({}, restore=True))
                        self.assertEqual(dest.read_bytes(), b"edited")

    def test_does_not_shadow_native_entry_or_choose_between_claimants(self):
        sync = icons["sync_wayland_aliases"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            apps = root / "user"
            system = root / "system" / "applications"
            system.mkdir(parents=True)
            name = "mytonwallet.desktop"
            with patch.dict(sync.__globals__, APPS=apps, STATE=root / "launchers.json"):
                with patch.object(icons["Gio"].AppInfo, "get_all", return_value=[]):
                    with patch.object(icons["GLib"], "get_system_data_dirs",
                                      return_value=[str(system.parent)]):
                        self.assertFalse(sync({name: [b"app1", b"app2"]}))
                        self.assertFalse(sync({name: [b"app1"], name.upper(): [b"app2"]}))
                        self.assertTrue(sync({name: [b"app1"]}))
                        (system / name).write_bytes(b"native")
                        self.assertTrue(sync({name: [b"app1"]}))
                        self.assertFalse((apps / name).exists())
                        self.assertEqual((system / name).read_bytes(), b"native")


if __name__ == "__main__":
    unittest.main()
