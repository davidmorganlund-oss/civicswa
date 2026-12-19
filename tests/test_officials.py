"""Legislators: members who left are dropped and their successors added."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import officials  # noqa: E402

FEED = """<ArrayOfMember xmlns="http://WSLWebServices.leg.wa.gov/">
<Member><Name>Mark Klicker</Name><Agency>House</Agency><District>16</District><Party>R</Party><Phone>(360) 786-7836</Phone><Email>Mark.Klicker@leg.wa.gov</Email></Member>
<Member><Name>Skyler Rude</Name><Agency>House</Agency><District>16</District><Party>R</Party><Phone>(360) 786-7828</Phone><Email>skyler.rude@leg.wa.gov</Email></Member>
<Member><Name>Perry Dozier</Name><Agency>Senate</Agency><District>16</District><Party>R</Party><Phone>(360) 786-7630</Phone><Email>Perry.Dozier@leg.wa.gov</Email></Member>
</ArrayOfMember>"""


def test_ld16_house_is_klicker_and_hastings():
    found = officials.parse_legislators(FEED, officials.DEPARTED["2025-26"])
    found = officials.add_members(found, officials.ADDED["2025-26"])
    house = found["16"]["house"]
    assert [m["name"] for m in house] == ["Colin Hastings", "Mark Klicker"]
    assert house[0]["phone"] == "(360) 786-7828" and house[0]["contact_form"].startswith("https://app.leg.wa.gov/")
    assert officials.extra_members(found) == []


def test_added_member_is_not_doubled_when_the_feed_lists_him():
    feed = FEED.replace("<Name>Skyler Rude</Name>", "<Name>Colin Hastings</Name>")
    found = officials.add_members(officials.parse_legislators(feed, officials.DEPARTED["2025-26"]), officials.ADDED["2025-26"])
    assert [m["name"] for m in found["16"]["house"]] == ["Colin Hastings", "Mark Klicker"]
