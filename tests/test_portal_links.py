"""CivicWeb and Diligent Community portals are read even though their
robots.txt asks automated readers to stay out (David's decision, 2026-11-30).
A source whose fetch is blocked by a robots check still shows as a link."""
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


def test_a_robots_blocked_source_becomes_a_link(tmp_path, monkeypatch):
    soon = (datetime.now(TZ) + timedelta(days=3)).replace(microsecond=0).isoformat()
    old = [{"id": "sequim-1", "source": "sequim", "start": soon, "title": "City Council", "host": "City of Sequim"}]

    def fake_get(url, params=None, robots=False):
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


def test_civicweb_and_diligent_portals_are_read_without_a_robots_check(tmp_path, monkeypatch):
    day = (datetime.now(TZ) + timedelta(days=3)).strftime("%Y-%m-%d 18:00")

    class Resp:
        def json(self):
            return [{"Id": 7, "Name": "City Council Regular Meeting", "MeetingDateTime": day,
                     "MeetingLocation": "City Hall"}]

    def fake_get(url, params=None, robots=False):
        assert not robots, "CivicWeb and Diligent portals are read without a robots.txt check"
        return Resp()

    events, status = run(tmp_path, monkeypatch, [
        {"id": "sequim", "name": "City of Sequim", "county": "Clallam", "area": "Sequim", "type": "civicweb",
         "tenant": "sequimwa", "homepage": "https://sequimwa.civicweb.net/Portal/MeetingSchedule.aspx"},
    ], [], fake_get)
    assert status["sequim"]["state"] == "ok"
    assert len(events) == 1 and events[0]["host"] == "City of Sequim"
