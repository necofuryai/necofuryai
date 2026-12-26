"""Rotate the two README illustrations together once per day in Japan."""

import random
import re
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "wave": "profile",
    "branch": "profile/branch",
    "night": "profile/night",
    "manuscript": "profile/manuscript",
}
STATE = re.compile(r"^<!-- profile-rotation: (\d{4}-\d{2}-\d{2}) ([a-z,]+) -->$", re.M)
IMAGES = ("header.svg", "footer.svg")


def rotate(markdown, today, choose=random.choice):
    """The last entry in the current cycle is the theme shown in both images."""
    matches = list(STATE.finditer(markdown))
    if len(matches) != 1:
        raise ValueError("Expected one profile-rotation comment")
    marker = matches[0]
    last_day = date.fromisoformat(marker[1])
    used = marker[2].split(",")
    if not set(used).issubset(THEMES) or len(used) != len(set(used)):
        raise ValueError("Unknown or repeated theme in profile-rotation")

    current = used[-1]
    for image in IMAGES:
        if markdown.count(f'src="./{THEMES[current]}/{image}"') != 1:
            raise ValueError(f"Expected exactly one {current} {image}")
    if last_day > today:
        raise ValueError("Profile rotation date is in the future")
    if last_day == today:
        return markdown

    # At a cycle boundary exclude yesterday only for the first draw.
    if len(used) == len(THEMES):
        used = []
    remaining = [name for name in THEMES if name not in used and name != current]
    selected = choose(remaining)
    used.append(selected)
    updated = STATE.sub(f"<!-- profile-rotation: {today} {','.join(used)} -->", markdown)
    for image in IMAGES:
        updated = updated.replace(
            f'src="./{THEMES[current]}/{image}"',
            f'src="./{THEMES[selected]}/{image}"',
        )
    return updated


def main():
    readme = ROOT / "README.md"
    original = readme.read_text(encoding="utf-8")
    today = datetime.now(ZoneInfo("Asia/Tokyo")).date()
    updated = rotate(original, today)
    if updated != original:
        readme.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
