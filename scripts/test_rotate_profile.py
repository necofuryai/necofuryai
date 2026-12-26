import unittest
from datetime import date, timedelta
from itertools import permutations
from xml.etree import ElementTree

from rotate_profile import IMAGES, ROOT, THEMES, rotate


DAY = date(2026, 12, 31)


def example(used, day=DAY):
    folder = THEMES[used[-1]]
    return (
        f"<!-- profile-rotation: {day} {','.join(used)} -->\n"
        f'<picture><img src="./{folder}/header.svg" /></picture>\n'
        '<img src="./profile/stats.svg" />\n'
        f'<picture><img src="./{folder}/footer.svg" /></picture>\n'
    )


class RotationTests(unittest.TestCase):
    def test_every_cycle_and_boundary(self):
        # Exercise all 4 × 18 possible orders, including the previous last day.
        self.assertEqual(len(THEMES), 4)
        for previous in THEMES:
            last_cycle = [name for name in THEMES if name != previous] + [previous]
            for order in permutations(THEMES):
                if order[0] == previous:
                    continue
                text = example(last_cycle)
                for index, theme in enumerate(order):
                    day = DAY + timedelta(days=index + 1)

                    def choose(options):
                        excluded = order[:index] or (previous,)
                        self.assertCountEqual(options, set(THEMES) - set(excluded))
                        return theme

                    text = rotate(text, day, choose)
                    self.assertEqual(text, example(order[: index + 1], day))
                    self.assertEqual(rotate(text, day, self.fail), text)

    def test_missed_days_only_advance_one_slot(self):
        later = DAY + timedelta(days=8)
        self.assertEqual(
            rotate(example(["wave", "night", "branch"]), later),
            example(["wave", "night", "branch", "manuscript"], later),
        )

    def test_invalid_state_or_mismatched_images_stop_rotation(self):
        valid = example(["night"])
        for bad in (
            valid.split("\n", 1)[1],
            valid + valid,
            valid.replace("night -->", "unknown -->"),
            example(["night", "night"]),
            example(["branch"], DAY + timedelta(days=1)),
            valid.replace("night/footer", "branch/footer"),
            valid + '<img src="./profile/night/header.svg" />',
        ):
            with self.subTest(markdown=bad), self.assertRaises(ValueError):
                rotate(bad, DAY)

    def test_artwork_exists_for_every_theme(self):
        for folder in THEMES.values():
            for image in IMAGES:
                svg = ElementTree.parse(ROOT / folder / image).getroot()
                self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
                self.assertIn("prefers-reduced-motion", "".join(svg.itertext()))

    def test_current_readme_rotates_without_changing_body(self):
        markdown = (ROOT / "README.md").read_text(encoding="utf-8")
        updated = rotate(markdown, date.max, lambda options: options[0])
        self.assertEqual(rotate(updated, date.max, self.fail), updated)
        self.assertEqual(
            markdown.split("</picture>", 1)[1].rsplit("<picture>", 1)[0],
            updated.split("</picture>", 1)[1].rsplit("<picture>", 1)[0],
        )


if __name__ == "__main__":
    unittest.main()
