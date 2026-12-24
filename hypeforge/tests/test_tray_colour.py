"""Tray icons in the style's own icon colour (Javier, 2026-10-17: "most icons are yellow, because of the
theme, with the exception of night-light, dropbox, and inSync"), and the restart with no gap."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "applets/tray"))
import hftint  # noqa: E402


def theme_tool():
    loader = importlib.machinery.SourceFileLoader("ht_tray", str(REPO / "applets/theme/hypeforge-theme"))
    spec = importlib.util.spec_from_loader("ht_tray", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def picture(colour, size=40, shape=True) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for x in range(8, 32):
        for y in range(8, 32):
            img.putpixel((x, y), (*colour, 255))
    return img


class Repaint(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def save(self, img, name):
        p = self.dir / name
        img.save(p)
        return str(p)

    def test_white_grey_and_black_pictures_are_one_colour_a_logo_is_not(self):
        self.assertTrue(hftint.one_colour(picture((255, 255, 255))))
        self.assertTrue(hftint.one_colour(picture((120, 120, 120))))
        self.assertTrue(hftint.one_colour(picture((10, 10, 10))))
        self.assertFalse(hftint.one_colour(picture((0, 97, 254))), "Dropbox blue is a colour of its own")

    def test_a_white_picture_takes_the_colour_and_keeps_its_shape(self):
        out = hftint.tinted(picture((255, 255, 255)), "#ffae33")
        self.assertEqual(out.getpixel((20, 20)), (0xff, 0xae, 0x33, 255))
        self.assertEqual(out.getpixel((2, 2))[3], 0, "outside the shape stays see-through")

    def test_a_black_picture_too(self):
        out = hftint.tinted(picture((0, 0, 0)), "#89b4fa")
        self.assertEqual(out.getpixel((20, 20)), (0x89, 0xb4, 0xfa, 255))

    def test_a_coloured_picture_takes_the_colour_too(self):
        """Javier, 2026-12-10: only the bell and the clipboard change colour; a logo wears the icon colour."""
        own = self.save(picture((0, 97, 254)), "logo.png")
        shown = Image.open(hftint.themed(own, "#ffae33", self.dir, 1)).convert("RGBA")
        self.assertEqual(shown.getpixel((shown.width // 2, 20)), (0xff, 0xae, 0x33, 255))

    def test_every_picture_loses_its_empty_sides_but_keeps_its_height(self):
        """Javier, 10-17: "inSync and dropbox look very close" — each icon's see-through border made the gap."""
        own = self.save(picture((255, 255, 255)), "white.png")       # a 24-wide shape in a 40-wide picture
        shown = Image.open(hftint.themed(own, "#ffae33", self.dir, 1))
        self.assertEqual(shown.size, (24, 40))

    def test_a_new_theme_gives_a_new_file_so_the_bar_loads_it(self):
        own = self.save(picture((255, 255, 255)), "white.png")
        a = hftint.themed(own, "#ffae33", self.dir, 1)
        b = hftint.themed(own, "#89b4fa", self.dir, 1)
        self.assertNotEqual(a, b)
        self.assertNotEqual(a, own)
        hftint.tidy(self.dir, {b})
        self.assertFalse(Path(a).exists(), "the old theme's copy is cleared away")
        self.assertTrue(Path(b).exists())

    def test_the_room_between_tray_icons_never_counts_on_empty_pieces(self):
        """Javier, 10-17: 5 px "is too little", 10. A margin on Waybar's tray piece also counted on the
        empty ones (46 px of nothing beside Dropbox): the rule is on the picture inside, pieces 2 to 10."""
        css = (REPO / "styles/rice/bar/style.css").read_text()
        rule = ", ".join(f"#tray .tray-{n} image" for n in range(2, 11)) + " { margin-left: 10px; }"
        self.assertIn(rule, css)
        self.assertNotIn(":first-child", css, "each picture is the only child of its piece: it matches them all")

    def test_a_small_icon_is_drawn_at_the_same_size(self):
        small = self.save(picture((255, 255, 255)).resize((16, 16)), "small.png")
        self.assertEqual(max(Image.open(hftint.themed(small, "#ffae33", self.dir, 1)).size), 40)

    def test_no_theme_colour_keeps_the_pictures_own_colour(self):
        own = self.save(picture((255, 255, 255)), "white.png")
        shown = Image.open(hftint.themed(own, None, self.dir, 1)).convert("RGBA")
        self.assertEqual(shown.getpixel((12, 20)), (255, 255, 255, 255))

    def test_the_colour_is_read_from_the_looks_file(self):
        css = self.dir / "colors.css"
        css.write_text("@define-color hf_icon          #ffae33;\n@define-color hf_tray_icon     #d4d8dd;\n")
        self.assertEqual(hftint.theme_colour(css), "#d4d8dd")
        css.write_text("@define-color hf_icon #FFAE33;\n")          # a look written before 10-17
        self.assertEqual(hftint.theme_colour(css), "#ffae33")


class EachStyle(unittest.TestCase):
    def test_every_style_paints_the_tray_like_its_other_icons(self):
        """The Rice's icons are the theme's icon colour, the Macs' the menu bar's text, Classic's its dim
        text, the others the bar's text: the tray matches each, on every theme."""
        ht = theme_tool()
        same_as = {"rice": "module_icon", "macos": "menubar_text", "mac-os-9": "menubar_text", "classic": "bar_fg_dim"}
        for theme_slug, theme in list(ht.themes().items())[:6]:
            for slug, style in ht.styles().items():
                self.assertEqual(ht.resolve("tray_icon", style, theme),
                                 ht.resolve(same_as.get(slug, "bar_fg"), style, theme), f"{slug} on {theme_slug}")

    def test_a_role_naming_itself_is_refused(self):
        ht = theme_tool()
        style = {"roles": {"tray_icon": "role:tray_icon"}}
        with self.assertRaises(ht.LookError):
            ht.resolve("tray_icon", style, next(iter(ht.themes().values())))

    WARNS = ("custom-cpu", "custom-temperature", "custom-disk")

    def test_only_news_and_trouble_change_colour(self):
        """Javier, 2026-12-10: "the only ones that should be changing colors are the bell and the clipboard
        when they have something to show. If not, then the bell and the clipboard, with all of rest should
        have the bar icons color for the theme." No state of a status piece or a tray picture has a colour
        of its own (a hover is not a state); the bell and the clipboard take their resting colour back.
        Since D-136 (Javier, 2026-12-24: "Yes, only when something's wrong") the processor, the temperature
        and the disk light too, only in their "warning" and "critical" states."""
        import re
        pieces = ("custom-nightlight", "custom-disk", "custom-memory", "custom-temperature", "custom-gpu",
                  "custom-cpu", "custom-clipboard", "custom-layout", "custom-drives", "custom-printers",
                  "bluetooth", "network", "wireplumber", "custom-power-panel", "custom-power",
                  "custom-notifications", "custom-tucked", "tray")
        allowed = {"#custom-notifications.unseen", "#custom-clipboard.new"}
        allowed |= {f"#{p}.{state}" for p in self.WARNS for state in ("warning", "critical")}
        for css in list((REPO / "styles").glob("*/bar/style.css")) + [REPO / "sway/waybar/style.css"]:
            text = re.sub(r"/\*.*?\*/", "", css.read_text(), flags=re.S)
            for sels, body in re.findall(r"([^{}]+)\{([^}]*)\}", text):
                if not re.search(r"(^|;)\s*(color|background-color|background)\s*:", body):
                    continue
                for sel in (s.strip() for s in sels.split(",")):
                    m = re.match(r"#(%s)((?:\.[\w-]+)+|\s*>\s*\.[\w-]+)$" % "|".join(map(re.escape, pieces)), sel)
                    if m and sel not in allowed:
                        self.fail(f"{css.relative_to(REPO)}: {sel} has a colour of its own")

    def test_trouble_lights_the_processor_the_temperature_and_the_disk(self):
        """D-136: yellow at "warning", red at "critical", on every style; the rule comes after the resting
        colour's, so it wins; a mounted USB drive (the disk's "has") isn't trouble and stays quiet."""
        import re
        for css in list((REPO / "styles").glob("*/bar/style.css")) + [REPO / "sway/waybar/style.css"]:
            text = re.sub(r"/\*.*?\*/", "", css.read_text(), flags=re.S)
            rules = [([s.strip() for s in sels.split(",")], body)
                     for sels, body in re.findall(r"([^{}]+)\{([^}]*)\}", text)]
            for piece in self.WARNS:
                rest = max(i for i, (sels, body) in enumerate(rules)
                           if f"#{piece}" in sels and re.search(r"(^|[;\s])color:", body))
                for state, colour in (("warning", "@hf_bell"), ("critical", "@hf_trouble")):
                    where = f"{css.relative_to(REPO)}: #{piece}.{state}"
                    lit = [(i, body) for i, (sels, body) in enumerate(rules) if f"#{piece}.{state}" in sels]
                    self.assertTrue(lit, where)
                    self.assertRegex(lit[-1][1], rf"color:\s*{colour}\s*;", where)
                    self.assertGreater(lit[-1][0], rest, where)

    def test_lit_the_clipboard_wears_the_bells_yellow(self):
        """Javier, 2026-12-10: "when the Bell and Clipboard are lit, they should be the same color, I would
        say the yellow of the bell is fine" — every style, so every theme."""
        import re
        for css in list((REPO / "styles").glob("*/bar/style.css")) + [REPO / "sway/waybar/style.css"]:
            text = re.sub(r"/\*.*?\*/", "", css.read_text(), flags=re.S)
            rules = re.findall(r"#custom-clipboard\.new\s*\{([^}]*)\}", text)
            self.assertTrue(rules, css)
            for body in rules:
                self.assertRegex(body, r"color:\s*@hf_bell\s*;", css.relative_to(REPO))

    def test_every_lit_colour_reads_on_every_bar(self):
        """D-132 (the trouble red since D-136): lit, they read on what the style's icons sit on (3:1 at least, the icons' level) and stand
        apart from the resting icons, on all 25 themes and all 7 styles (Classic on Light Gray was 1.2:1)."""
        ht = theme_tool()
        for theme_slug, theme in ht.themes().items():
            for slug, style in ht.styles().items():
                bg, icon = ht.resolve("icon_background", style, theme), ht.resolve("tray_icon", style, theme)
                for role in ("bar_bell", "bar_new", "bar_trouble"):
                    c = ht.resolve(role, style, theme)
                    where = f"{role} on {slug} / {theme_slug}"
                    self.assertGreaterEqual(ht._contrast(c, bg), ht.VISIBLE, where)
                    self.assertGreaterEqual(max(abs(x - y) for x, y in zip(ht.hex_rgb(c), ht.hex_rgb(icon))),
                                            ht.APART, where)

    def test_no_style_greys_the_moon_by_day(self):
        """Javier, 10-17: by day the moon wears the other icons' colour (only warm and off have their own)."""
        for css in list((REPO / "styles").glob("*/bar/style.css")) + [REPO / "sway/waybar/style.css"]:
            self.assertNotIn("#custom-nightlight.day", css.read_text(), css.parent.parent.name)


if __name__ == "__main__":
    unittest.main()
