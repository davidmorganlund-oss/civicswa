"""Washington-only parts: the legislator readers and the link check over this
site's own pages. The calendar connectors are tested in the shared engine."""

import sys
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import build  # noqa: E402

TZ = ZoneInfo("America/Los_Angeles")


def test_officials_parsers():
    import officials
    from datetime import date as d
    assert officials.biennium_for(d(2026, 11, 11)) == "2025-26"
    assert officials.biennium_for(d(2027, 1, 12)) == "2027-28"
    # New members are sworn in on the second Monday of January (Jan 11, 2027).
    assert officials.biennium_for(d(2027, 1, 1)) == "2025-26"
    assert officials.biennium_for(d(2027, 1, 10)) == "2025-26"
    assert officials.biennium_for(d(2027, 1, 11)) == "2027-28"
    assert officials.term_start(2029) == d(2029, 1, 8)
    assert officials.previous_biennium("2027-28") == "2025-26"
    xml = """<ArrayOfMember xmlns="http://WSLWebServices.leg.wa.gov/">
      <Member><Id>1</Id><Name>Pat Example</Name><Agency>House</Agency><Party>R</Party><District>20</District>
        <Phone>(360) 555-0100</Phone><Email>pat@example.org</Email></Member>
      <Member><Id>2</Id><Name>Sam Sample</Name><Agency>Senate</Agency><Party>D</Party><District>20</District></Member>
    </ArrayOfMember>"""
    leg = officials.parse_legislators(xml)
    assert leg["20"]["house"][0] == {"name": "Pat Example", "party": "Republican",
                                     "phone": "(360) 555-0100", "email": "pat@example.org"}
    assert leg["20"]["senate"][0]["party"] == "Democrat"
    # Members who left the seat are dropped; the log flags any district still over its seats.
    left = officials.parse_legislators(xml, {("senate", "20", "Sam Sample")})
    assert left["20"]["senate"] == [] and left["20"]["house"][0]["name"] == "Pat Example"
    crowded = {"5": {"senate": [{"name": "A"}, {"name": "B"}], "house": [{"name": "C"}, {"name": "D"}]}}
    assert officials.extra_members(crowded) == ["LD 5 senate: A, B"]
    assert not officials.extra_members(leg)
    rows = [{"name": {"official_full": "A Senator"}, "terms": [{"type": "sen", "state": "WA", "party": "Democrat"}]},
            {"name": {"first": "B", "last": "Rep"}, "terms": [{"type": "rep", "state": "WA", "district": 10}]},
            {"name": {"official_full": "Other"}, "terms": [{"type": "rep", "state": "OR", "district": 1}]}]
    c = officials.parse_congress(rows)
    assert c["senators"][0]["name"] == "A Senator" and c["house"]["10"]["name"] == "B Rep" and len(c["house"]) == 1



def test_link_check_lists_and_judges():
    import links
    urls = links.site_links()
    assert urls and all(u.startswith(("http://", "https://")) for u in urls)
    from urllib.parse import urlparse
    assert not any(urlparse(u).hostname in ("civicswa.org", "www.civicswa.org") for u in urls)
    # Only 404, 410 or a host name that no longer exists counts as broken. A bot
    # check, a dropped connection or a timeout still opens for people.
    out = links.broken([("a", 404, ""), ("b", 403, "bot-check"), ("c", 0, "dropped"), ("d", 0, "ReadTimeout"),
                        ("e", 410, ""), ("f", 0, "DNS")])
    assert out == ["- Broken (404): a", "- Broken (410): e", "- Broken (site no longer exists): f"]
