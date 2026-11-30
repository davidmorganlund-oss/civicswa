"""Calendars whose sites ask automated readers to stay out (robots.txt), such
as CivicWeb and Diligent Community portals, are not copied. The nightly run
lists them as links to their own agenda pages instead."""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import build  # noqa: E402

TZ = ZoneInfo("America/Los_Angeles")


def run(tmp_path, monkeypatch, sources, old_events, fake_get):
    cfg = tmp_path / "sources.yml"
    cfg.write_text(yaml.safe_dump({"timezone": "America/Los_Angeles", "window_days": 30, "sources": sources}))
    out = tmp_path / "data"
    out.mkdir()
    (out / "events.json").write_text(json.dumps({"events": old_events}))
    monkeypatch.setattr(build, "CONFIG", cfg)
    monkeypatch.setattr(build, "OUT", out)
    monkeypatch.setattr(build, "get", fake_get)
    assert build.main() == 0
    return (json.loads((out / "events.json").read_text())["events"],
            {s["id"]: s for s in json.loads((out / "status.json").read_text())["sources"]})


def test_civicweb_asks_robots_first_and_becomes_a_link(tmp_path, monkeypatch):
    soon = (datetime.now(TZ) + timedelta(days=3)).replace(microsecond=0).isoformat()
    old = [{"id": "sequim-1", "source": "sequim", "start": soon, "title": "City Council", "host": "City of Sequim"}]

    def fake_get(url, params=None, robots=False):
        assert robots, "CivicWeb calendars are read only after a robots.txt check"
        raise build.RobotsBlocked("robots.txt at sequimwa.civicweb.net asks automated readers not to read it")

    events, status = run(tmp_path, monkeypatch, [
        {"id": "sequim", "name": "City of Sequim", "county": "Clallam", "area": "Sequim", "type": "civicweb",
         "tenant": "sequimwa", "homepage": "https://sequimwa.civicweb.net/Portal/MeetingSchedule.aspx"},
    ], old, fake_get)

    # Last night's copy of its meetings is not carried over either.
    assert events == []
    s = status["sequim"]
    assert s["state"] == "link" and s["ok"] and s["count"] == 0
    assert s["homepage"].endswith("/Portal/MeetingSchedule.aspx")
    assert s["area"] == "Sequim" and s["county"] == "Clallam"
    assert not s["failing_since"]  # not an outage, so no alert


def test_a_civicweb_site_that_allows_us_is_read_as_before(tmp_path, monkeypatch):
    day = (datetime.now(TZ) + timedelta(days=3)).strftime("%Y-%m-%d 18:00")

    class Resp:
        def json(self):
            return [{"Id": 7, "Name": "City Council Regular Meeting", "MeetingDateTime": day,
                     "MeetingLocation": "City Hall"}]

    def fake_get(url, params=None, robots=False):
        assert robots
        return Resp()

    events, status = run(tmp_path, monkeypatch, [
        {"id": "sequim", "name": "City of Sequim", "county": "Clallam", "area": "Sequim", "type": "civicweb",
         "tenant": "sequimwa", "homepage": "https://sequimwa.civicweb.net/Portal/MeetingSchedule.aspx"},
    ], [], fake_get)
    assert status["sequim"]["state"] == "ok"
    assert len(events) == 1 and events[0]["host"] == "City of Sequim"
