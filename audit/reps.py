"""One-off: My Reps lookup with ordinary home and business addresses across each state."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ADDR = {
 "civicswa.org": ["601 4th Ave E, Olympia", "600 4th Ave, Seattle, WA 98104", "808 W Spokane Falls Blvd, Spokane, WA", "210 E 13th St, Vancouver, WA", "129 N 2nd St, Yakima, WA", "301 S Thor St, Spokane, WA"],
 "civicsid.org": ["700 W Jefferson St, Boise", "710 E Mullan Ave, Coeur d'Alene, ID", "911 N 7th Ave, Pocatello, ID", "321 2nd Ave E, Twin Falls, ID", "308 Constitution Way, Idaho Falls, ID"],
 "civicsor.org": ["900 Court St NE, Salem", "1221 SW 4th Ave, Portland, OR", "710 NW Wall St, Bend, OR", "125 E 8th Ave, Eugene, OR", "411 W 8th St, Medford, OR"],
}
OUT = Path("audit-results"); OUT.mkdir(exist_ok=True)
res = {}
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for site, addrs in ADDR.items():
        for lang in ("", "es/"):
            for a in addrs if not lang else addrs[:2]:
                ctx = br.new_context(service_workers="block"); pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                bad = []
                pg.on("response", lambda r: bad.append(f"{r.status} {r.url[:150]}") if r.status >= 400 else None)
                try:
                    pg.goto(f"https://{site}/{lang}reps.html", wait_until="networkidle", timeout=60000)
                    pg.fill("#address", a); pg.press("#address", "Enter")
                    for _ in range(40):
                        pg.wait_for_timeout(1000)
                        t = pg.inner_text("#results")
                        if len(t.strip()) > 300 or ("could not" in t or "No pudimos" in t): break
                    pg.wait_for_timeout(3000)
                    txt = pg.inner_text("#results")
                    links = pg.evaluate("() => [...document.querySelectorAll('#results a[href]')].map(a => a.href)")
                    res[f"{site}/{lang}{a}"] = {"text": txt[:2500], "links": links, "errors": errs, "bad": bad}
                except Exception as e:
                    res[f"{site}/{lang}{a}"] = {"error": repr(e)[:200], "errors": errs, "bad": bad,
                                                "text": pg.inner_text("#results")[:500] if pg.query_selector("#results") else None}
                ctx.close()
    br.close()
(OUT / "reps.json").write_text(json.dumps(res, indent=1))
