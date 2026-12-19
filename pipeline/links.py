"""Weekly link check (.github/workflows/links.yml).

Reads every outside link in the pages, the guides, the reps lookup's checked
council links and the county and city cards (site/data/local.json, including
each county's emergency management links), and lists
the ones that are clearly broken, so moved pages get fixed.

Only clear failures count as broken: 404 or 410, or a host name that no
longer exists. Bot-check pages (Cloudflare, Akamai...) and hosts that drop
connections from GitHub's servers work for people, so they are not listed;
nor are 401, 403, 429 and 5xx, which usually mean a bot block or a busy
server. The sorting is the shared engine's (engine/civics/linkcheck.py). Pages a site's robots.txt asks automated
readers to stay out of are skipped.
"""
from __future__ import annotations

import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib import robotparser
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
_ENGINE = Path(os.environ.get("CIVICS_ENGINE") or ROOT / "engine") / "civics"
if str(_ENGINE) not in sys.path:
    sys.path.insert(0, str(_ENGINE))
import linkcheck  # noqa: E402  (shared with the engine's nightly link check)
SITE = ROOT / "site"
UA = "CivicsWA/0.1 (BarNone nonprofit civic calendar; link check; contact admin@barnoneinc.org)"
HREF = re.compile(r'href="(https?://[^"#]+)"')
JS_URL = re.compile(r"url: '(https?://[^']+)'")
SKIP_HOSTS = {"civicswa.org", "www.civicswa.org"}
_robots: dict[str, robotparser.RobotFileParser | None] = {}


def site_links() -> list[str]:
    urls = set()
    for page in sorted(SITE.glob("*.html")) + sorted((SITE / "guides").glob("*.html")) + sorted((SITE / "es").glob("*.html")):
        urls.update(HREF.findall(page.read_text(encoding="utf-8")))
    urls.update(JS_URL.findall((SITE / "reps.js").read_text(encoding="utf-8")))
    local = json.loads((SITE / "data" / "local.json").read_text(encoding="utf-8"))
    for group in ("counties", "cities"):
        for entry in local.get(group, {}).values():
            for key in ("site", "boards", "meetings"):
                if isinstance(entry.get(key), str):
                    urls.add(entry[key])
            for key in ("url", "alerts_url", "zones_url"):
                if isinstance((entry.get("emergency") or {}).get(key), str):
                    urls.add(entry["emergency"][key])
            for item in entry.get("schools", []) + entry.get("districts", []):
                if isinstance(item.get("site"), str):
                    urls.add(item["site"])
    urls = {u.replace("&amp;", "&") for u in urls if u.startswith(("http://", "https://"))}
    return sorted(u for u in urls if urlsplit(u).hostname not in SKIP_HOSTS)


def allowed(url: str) -> bool:
    """False when the site's robots.txt asks automated readers to stay out."""
    parts = urlsplit(url)
    base = f"{parts.scheme}://{parts.netloc}"
    if base not in _robots:
        import requests
        parser = robotparser.RobotFileParser()
        try:
            r = requests.get(base + "/robots.txt", headers={"User-Agent": UA}, timeout=15)
            parser.parse(r.text.splitlines() if r.status_code == 200 else [])
        except Exception:
            parser.parse([])
        _robots[base] = parser
    return _robots[base].can_fetch(UA, url)


def check(url: str) -> tuple[str, int, str]:
    if not allowed(url):
        return url, -1, "robots"
    status, note, _final = linkcheck.fetch(url, UA)
    return url, status, note


def broken(results) -> list[str]:
    bad = [(u, c, e) for u, c, e in results if linkcheck.broken(c, e)]
    return [f"- Broken ({c or 'site no longer exists'}): {u}" for u, c, e in bad]


def main() -> int:
    urls = site_links()
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(check, urls))
    lines = broken(results)
    print(f"Checked {len(urls)} outside links.")
    print("\n".join(lines) or "No broken links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
