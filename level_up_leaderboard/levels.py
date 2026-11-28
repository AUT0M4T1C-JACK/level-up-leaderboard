"""Birthday / level math and the ASCII leaderboard renderer.

Everything here is pure (no Discord) so it can be unit tested.
"""

import calendar
from datetime import date, datetime
from zoneinfo import ZoneInfo

ATLANTA_TZ = ZoneInfo("America/New_York")

# Discord messages are capped at 2000 characters; stay well under it.
MAX_LEADERBOARD_CHARS = 1900


def atlanta_today() -> date:
    return datetime.now(ATLANTA_TZ).date()


def birthday_in_year(month: int, day: int, year: int) -> date:
    """Date the birthday is celebrated in ``year`` (Feb 29 falls back to Feb 28 in non-leap years)."""
    if month == 2 and day == 29 and not calendar.isleap(year):
        return date(year, 2, 28)
    return date(year, month, day)


def is_birthday(month: int, day: int, today: date) -> bool:
    return birthday_in_year(month, day, today.year) == today


def level_on(day: int, month: int, year: int, today: date) -> int:
    """The person's level (age) on ``today``."""
    return today.year - year - (today < birthday_in_year(month, day, today.year))


def render_leaderboard(entries: list[tuple[int, str, int, date]]) -> str:
    """Render ``(user_id, name, level, birthdate)`` entries as a ranked bar chart."""
    title = "LEVEL UP LEADERBOARD"
    if not entries:
        return f"```\n{title}\n\nNo one has registered yet. Use /birthday set to join!\n```"

    # Highest level first; ties go to whoever levelled up earliest (the older birthday).
    ranked = sorted(entries, key=lambda entry: (-entry[2], entry[3], entry[1].lower()))
    content = f"```\n{title}\n{'=' * len(title)}```"
    for index, (user_id, _, level, _) in enumerate(ranked):
        bar = "#" * max(level, 0)
        line = f"`{index + 1}.`<@{user_id}>\n`Lv {level} |{bar}`"
        separator = "" if index == 0 else "\n"
        remaining = len(ranked) - index - 1
        overflow_size = len(f"\n... and {remaining} more") if remaining else 0
        if len(content) + len(separator) + len(line) + overflow_size > MAX_LEADERBOARD_CHARS:
            content += f"\n... and {len(ranked) - index} more"
            break
        content += separator + line

    return content
