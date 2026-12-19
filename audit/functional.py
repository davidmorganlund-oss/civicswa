"""One-off smoke test of the interactive parts of a live Civics site:
calendar (every county and its cities, search), My Reps lookup, legislature
bill search, in English and Spanish, desktop and phone. Writes
audit-results/<site>-functional.json and a few phone screenshots."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = sys.argv[1]; ORIGIN = f"https://{SITE}"
OUT = Path("audit-results"); OUT.mkdir(exist_ok=True)
SHOTS = OUT / "shots"; SHOTS.mkdir(exist_ok=True)
ADDR = {"civicswa.org": "416 Sid Snyder Ave SW, Olympia, WA 98504",
        "civicsid.org": "700 W Jefferson St, Boise, ID 83702",
        "civicsor.org": "900 Court St NE, Salem, OR 97301"}[SITE]
res = {"site": SITE, "calendar": {}, "reps": {}, "legislature": {}, "errors": []}

def items(pg):
    return pg.evaluate("() => { const l = document.getElementById('list'); if (!l) return -1; return l.querySelectorAll('li, article, .event, .meeting').length }")

def text(pg, sel, n=700):
    return pg.evaluate(f"() => {{ const e = document.querySelector({json.dumps(sel)}); return e ? e.innerText.slice(0,{n}) : null }}")

with sync_playwright() as pw:
    br = pw.chromium.launch()
    for lang in ("", "es/"):
        for kind, ctxargs in (("desktop", {"viewport": {"width": 1280, "height": 900}}), ("phone", pw.devices["iPhone 13"])):
            ctx = br.new_context(**ctxargs, service_workers="block")
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            key = f"{lang or 'en/'}{kind}"
            # ---- calendar
            pg.goto(ORIGIN + "/" + lang, wait_until="networkidle", timeout=60000); pg.wait_for_timeout(1500)
            cal = {"initial_items": items(pg), "list_text": text(pg, "#list", 400),
                   "heading": text(pg, "#heading", 200), "updated": text(pg, "#updated", 120)}
            if kind == "phone":
                pg.screenshot(path=str(SHOTS / f"{SITE}-{(lang or 'en/').strip('/')}-home.jpg"), type="jpeg", quality=45, full_page=False)
            counties = pg.evaluate("() => { const s = document.getElementById('county'); return s ? [...s.options].map(o => o.value).filter(Boolean) : [] }")
            cal["counties"] = {}
            if kind == "desktop":
                for c in counties:
                    try:
                        pg.select_option("#county", c); pg.wait_for_timeout(500)
                        cities = pg.evaluate("() => { const s = document.getElementById('city'); return s && !s.disabled ? [...s.options].map(o => o.value).filter(Boolean) : [] }")
                        entry = {"items": items(pg), "cities": len(cities), "empty_text": text(pg, "#list .empty", 160)}
                        cz = {}
                        for ci in cities:
                            pg.select_option("#city", ci); pg.wait_for_timeout(300)
                            cz[ci] = items(pg)
                        entry["city_items"] = cz
                        cal["counties"][c] = entry
                    except Exception as e:
                        cal["counties"][c] = {"error": repr(e)[:200]}
                pg.goto(ORIGIN + "/" + lang, wait_until="networkidle"); pg.wait_for_timeout(1000)
            for q in ("school", "council", "housing"):
                try:
                    pg.fill("#q", q); pg.wait_for_timeout(900)
                    cal[f"search_{q}"] = items(pg)
                except Exception as e:
                    cal[f"search_{q}"] = repr(e)[:150]
            res["calendar"][key] = cal
            # ---- reps
            try:
                pg.goto(ORIGIN + "/" + lang + "reps.html", wait_until="networkidle", timeout=60000)
                pg.fill("#address", ADDR); pg.press("#address", "Enter")
                pg.wait_for_timeout(12000)
                res["reps"][key] = {"results": text(pg, "#results", 1500),
                                    "links": pg.evaluate("() => [...document.querySelectorAll('#results a[href]')].length")}
                if kind == "phone":
                    pg.screenshot(path=str(SHOTS / f"{SITE}-{(lang or 'en/').strip('/')}-reps.jpg"), type="jpeg", quality=45, full_page=True)
            except Exception as e:
                res["reps"][key] = {"error": repr(e)[:200]}
            # ---- legislature
            try:
                pg.goto(ORIGIN + "/" + lang + "legislature.html", wait_until="networkidle", timeout=60000); pg.wait_for_timeout(1500)
                before = text(pg, "main", 600)
                if pg.query_selector("#bill"):
                    pg.fill("#bill", "budget"); pg.wait_for_timeout(1500)
                res["legislature"][key] = {"before": before, "after_search": text(pg, "main", 900)}
            except Exception as e:
                res["legislature"][key] = {"error": repr(e)[:200]}
            res["errors"] += [f"{key}: {e}" for e in errs]
            ctx.close()
    br.close()
(OUT / f"{SITE}-functional.json").write_text(json.dumps(res, indent=1))
print(json.dumps({k: (v if k != 'calendar' else {kk: vv.get('initial_items') for kk, vv in v.items()}) for k, v in res.items()})[:3000])
