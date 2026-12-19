"""One-off full audit of the live Civics sites (run from a GitHub runner).

For each site: crawls every page reachable from /, /es/ and sitemap.xml in a
real browser (desktop and phone), and records HTTP status, script errors,
failed requests, broken images, missing alt text, broken in-page anchors,
phone-width overflow, axe-core WCAG 2.1 AA problems and basic page metadata.
Then checks every outside link found on the pages and in the site's data files.
Writes audit-results/<site>.json.
"""
from __future__ import annotations

import json, re, socket, ssl, sys, time, datetime as dt
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
import xml.etree.ElementTree as ET

import requests
from playwright.sync_api import sync_playwright

SITE = sys.argv[1]
ORIGIN = f"https://{SITE}"
OUT = Path("audit-results"); OUT.mkdir(exist_ok=True)
AXE = Path("node_modules/axe-core/axe.min.js").read_text()
BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
HTML_EXT = ("", ".html", "/")

def norm(u: str) -> str:
    p = urlsplit(u)
    host = (p.hostname or "").lower()
    if host == "www." + SITE: host = SITE
    path = p.path or "/"
    q = p.query
    last = path.rsplit("/", 1)[-1]
    if path.endswith("/") or last.endswith(".html") or "." not in last:
        q = ""   # pages: one visit per path
    return urlunsplit(("https", host, path, q, ""))

def internal(u: str) -> bool:
    h = (urlsplit(u).hostname or "").lower()
    return h in (SITE, "www." + SITE)

def is_page(u: str) -> bool:
    path = urlsplit(u).path
    last = path.rsplit("/", 1)[-1]
    return path.endswith("/") or last.endswith(".html") or "." not in last

result = {"site": SITE, "started": dt.datetime.utcnow().isoformat() + "Z",
          "pages": {}, "internal_files": {}, "external": {}, "infra": {}}

# ---------- infrastructure ----------
def infra():
    r = {}
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((SITE, 443), timeout=15) as s:
            with ctx.wrap_socket(s, server_hostname=SITE) as ss:
                cert = ss.getpeercert()
        r["cert_expires"] = cert["notAfter"]
    except Exception as e:
        r["cert_error"] = repr(e)[:200]
    for start in (f"http://{SITE}/", f"https://www.{SITE}/", f"http://www.{SITE}/", f"https://{SITE}/es/"):
        try:
            x = requests.get(start, timeout=20, headers={"User-Agent": BROWSER_UA})
            r[start] = {"status": x.status_code, "final": x.url,
                        "chain": [h.status_code for h in x.history]}
        except Exception as e:
            r[start] = {"error": repr(e)[:200]}
    for p in ("/robots.txt", "/sitemap.xml", "/manifest.webmanifest", "/sw.js", "/favicon.ico",
              "/this-page-does-not-exist-audit.html"):
        try:
            x = requests.get(ORIGIN + p, timeout=20, headers={"User-Agent": BROWSER_UA})
            r[p] = {"status": x.status_code, "type": x.headers.get("content-type"), "bytes": len(x.content)}
            if p == "/manifest.webmanifest" and x.ok:
                m = x.json(); icons = {}
                for ic in m.get("icons", []):
                    iu = urljoin(ORIGIN + p, ic["src"])
                    icons[iu] = requests.get(iu, timeout=20).status_code
                r["manifest_icons"] = icons
                r["manifest_start_url"] = m.get("start_url")
        except Exception as e:
            r[p] = {"error": repr(e)[:200]}
    return r

result["infra"] = infra()

# ---------- seeds ----------
seeds = [ORIGIN + "/", ORIGIN + "/es/"]
sitemap_urls = []
try:
    sm = requests.get(ORIGIN + "/sitemap.xml", timeout=20).text
    root = ET.fromstring(sm)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
    for url in root.findall("s:url", ns):
        sitemap_urls.append(url.find("s:loc", ns).text.strip())
        for alt in url.findall("x:link", ns):
            sitemap_urls.append(alt.get("href"))
except Exception as e:
    result["infra"]["sitemap_error"] = repr(e)[:200]
result["sitemap_urls"] = sorted(set(sitemap_urls))
seeds += sitemap_urls

PAGE_JS = r"""
() => {
  const abs = (u) => { try { return new URL(u, location.href).href } catch(e) { return null } };
  const links = [...document.querySelectorAll('a[href]')].map(a => ({
      href: abs(a.getAttribute('href')), raw: a.getAttribute('href'),
      text: (a.innerText || a.getAttribute('aria-label') || '').trim().slice(0, 80),
      target: a.target || ''}));
  const res = [...document.querySelectorAll('link[href],script[src],img[src],source[src],iframe[src]')]
      .map(e => abs(e.getAttribute('href') || e.getAttribute('src')));
  const imgs = [...document.querySelectorAll('img')].map(i => ({
      src: i.currentSrc || i.src, alt: i.getAttribute('alt'),
      broken: i.complete && i.naturalWidth === 0 && !!(i.currentSrc || i.src)}));
  const ids = [...document.querySelectorAll('[id],a[name]')].map(e => e.id || e.getAttribute('name'));
  const meta = (n) => { const m = document.querySelector(n); return m ? (m.getAttribute('content') || m.getAttribute('href')) : null };
  const hreflang = [...document.querySelectorAll('link[rel=alternate][hreflang]')].map(l => [l.hreflang, abs(l.getAttribute('href'))]);
  const body = document.body ? document.body.innerText : '';
  return {title: document.title, lang: document.documentElement.lang,
          description: meta('meta[name=description]'), canonical: meta('link[rel=canonical]'),
          robots: meta('meta[name=robots]'), og_image: meta('meta[property="og:image"]'),
          viewport: meta('meta[name=viewport]'),
          h1: [...document.querySelectorAll('h1')].map(h => h.innerText.trim().slice(0,80)),
          hreflang, links, res, imgs, ids,
          text_len: body.length,
          placeholders: (body.match(/undefined|NaN|\[object Object\]|\{\{|Loading…|Loading\.\.\./g) || []).slice(0,10),
          empty_links: [...document.querySelectorAll('a[href]')].filter(a => !(a.innerText||'').trim() && !a.getAttribute('aria-label') && !a.querySelector('img[alt]:not([alt=""]),svg[aria-label],[aria-label]')).length};
}
"""

OVERFLOW_JS = r"""
() => {
  const W = document.documentElement.clientWidth;
  const sw = document.documentElement.scrollWidth;
  const bad = [];
  if (sw > W + 1) {
    for (const el of document.querySelectorAll('body *')) {
      const r = el.getBoundingClientRect();
      if (r.width > 0 && r.right > W + 1) {
        const cs = getComputedStyle(el);
        let p = el.parentElement, clipped = false;
        while (p) { const pcs = getComputedStyle(p); if (/(auto|scroll|hidden|clip)/.test(pcs.overflowX)) { clipped = true; break } p = p.parentElement }
        if (!clipped && cs.position !== 'fixed') bad.push((el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '')).slice(0,100) + ' right=' + Math.round(r.right));
      }
      if (bad.length >= 8) break;
    }
  }
  const small = [...document.querySelectorAll('a[href],button,input,select,textarea')].filter(e => {
     const r = e.getBoundingClientRect(); if (!r.width || !r.height) return false;
     const inline = getComputedStyle(e).display === 'inline' && e.closest('p,li,td');
     return !inline && (r.width < 24 || r.height < 24);
  }).length;
  const fs = [...document.querySelectorAll('p,li,td,a,span,label')].filter(e => e.innerText && e.innerText.trim() && parseFloat(getComputedStyle(e).fontSize) < 12).length;
  return {client_width: W, scroll_width: sw, overflowing: bad, small_targets: small, tiny_text: fs};
}
"""

def crawl():
    queue, seen = [], set()
    for s in seeds:
        n = norm(s)
        if n not in seen: seen.add(n); queue.append(n)
    data_urls = set()
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        desk = br.new_context(viewport={"width": 1280, "height": 900}, user_agent=BROWSER_UA,
                              service_workers="block")
        axectx = br.new_context(viewport={"width": 1280, "height": 900}, bypass_csp=True, service_workers="block")
        mob = br.new_context(**pw.devices["iPhone 13"], service_workers="block")
        while queue:
            url = queue.pop(0)
            if not is_page(url):
                continue
            rec = {"console": [], "pageerrors": [], "failed": [], "bad_responses": []}
            pg = desk.new_page()
            pg.on("console", lambda m, rec=rec: rec["console"].append(f"{m.type}: {m.text[:300]}") if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e, rec=rec: rec["pageerrors"].append(str(e)[:300]))
            pg.on("requestfailed", lambda r, rec=rec: rec["failed"].append(f"{r.url[:200]} {r.failure}"))
            def onresp(r, rec=rec):
                if r.status >= 400: rec["bad_responses"].append(f"{r.status} {r.url[:200]}")
                u = r.url
                if internal(u) and ("/data/" in u) and u.split("?")[0].endswith(".json"):
                    data_urls.add(u.split("?")[0])
            pg.on("response", onresp)
            try:
                resp = pg.goto(url, wait_until="networkidle", timeout=45000)
                rec["status"] = resp.status if resp else None
                rec["final_url"] = pg.url
                pg.wait_for_timeout(800)
                info = pg.evaluate(PAGE_JS)
                rec.update({k: v for k, v in info.items() if k not in ("links", "res", "ids")})
                rec["links"] = info["links"]; rec["ids"] = info["ids"]; rec["res"] = [r for r in info["res"] if r]
            except Exception as e:
                rec["error"] = repr(e)[:300]
            pg.close()
            # accessibility: separate page that ignores the site's CSP so axe can load
            ap = axectx.new_page()
            try:
                ap.goto(url, wait_until="networkidle", timeout=45000)
                ap.wait_for_timeout(800)
                ap.evaluate(AXE)
                rec["axe"] = ap.evaluate("""async () => { const r = await axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa']}});
                    return r.violations.map(v => ({id: v.id, impact: v.impact, help: v.help, count: v.nodes.length,
                       targets: v.nodes.slice(0,4).map(n => n.target.join(' ')), summary: (v.nodes[0]||{}).failureSummary ? v.nodes[0].failureSummary.slice(0,300) : ''})) }""")
            except Exception as e:
                rec["axe_error"] = repr(e)[:300]
            ap.close()
            # phone
            mp = mob.new_page()
            merr = []
            mp.on("pageerror", lambda e: merr.append(str(e)[:300]))
            try:
                mp.goto(url, wait_until="networkidle", timeout=45000)
                mp.wait_for_timeout(600)
                rec["mobile"] = mp.evaluate(OVERFLOW_JS)
                rec["mobile"]["pageerrors"] = merr
            except Exception as e:
                rec["mobile"] = {"error": repr(e)[:300]}
            mp.close()
            result["pages"][url] = rec
            print(f"[{len(result['pages'])}] {rec.get('status')} {url} axe={len(rec.get('axe', []))} err={len(rec['pageerrors'])}", flush=True)
            for l in rec.get("links", []):
                h = l["href"]
                if h and internal(h) and h.startswith(("http://", "https://")):
                    n = norm(h)
                    if n not in seen:
                        seen.add(n)
                        if is_page(n): queue.append(n)
        br.close()
    return data_urls

data_urls = crawl()

# ---------- internal links: targets, fragments, non-page files ----------
ids_by_page = {u: set(r.get("ids", [])) for u, r in result["pages"].items()}
broken_internal, bad_fragments, internal_files = [], [], defaultdict(set)
for u, r in result["pages"].items():
    for l in r.get("links", []):
        h = l["href"]
        if not h or not internal(h): continue
        target = norm(h); frag = urlsplit(h).fragment
        if is_page(target):
            t = result["pages"].get(target)
            if t is None or (t.get("status") or 0) >= 400:
                broken_internal.append({"from": u, "href": l["raw"], "status": t.get("status") if t else "not crawled"})
            elif frag and frag not in ids_by_page.get(target, set()) and not frag.startswith((":~:", "/")):
                bad_fragments.append({"from": u, "href": l["raw"]})
        else:
            internal_files[target].add(u)
    for res in r.get("res", []):
        if internal(res): internal_files[norm(res)].add(u)

def head(u):
    try:
        x = requests.get(u, timeout=25, headers={"User-Agent": BROWSER_UA}, stream=True); x.close()
        return u, x.status_code
    except Exception as e:
        return u, repr(e)[:100]
with ThreadPoolExecutor(8) as ex:
    for u, st in ex.map(head, internal_files):
        result["internal_files"][u] = {"status": st, "from": sorted(internal_files[u])[:5]}
result["broken_internal"] = broken_internal
result["bad_fragments"] = bad_fragments

# ---------- external links ----------
ext_from = defaultdict(set)
for u, r in result["pages"].items():
    for l in r.get("links", []):
        h = l["href"]
        if h and h.startswith(("http://", "https://")) and not internal(h):
            ext_from[h.split("#")[0]].add(u)
URL_RE = re.compile(r'https?://[^\s"\'<>\\]+')
data_urls |= {ORIGIN + "/data/" + n for n in ("local.json", "calendar.json", "events.json", "officials.json",
              "county_officials.json", "mayors.json", "federal.json", "disasters.json", "status.json")}
result["data_files"] = {}
for du in sorted(data_urls):
    try:
        x = requests.get(du, timeout=30)
        result["data_files"][du] = x.status_code
        if x.ok:
            for m in set(URL_RE.findall(x.text)):
                m = m.rstrip(".,);]").replace("\\u0026", "&")
                if not internal(m) and "schema.org" not in m:
                    ext_from[m.split("#")[0]].add(du)
    except Exception as e:
        result["data_files"][du] = repr(e)[:100]

host_last = defaultdict(float)
def ext_check(u):
    for attempt in range(2):
        try:
            x = requests.get(u, timeout=25, allow_redirects=True, stream=True,
                             headers={"User-Agent": BROWSER_UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
                                      "Accept-Language": "en-US,en;q=0.9"})
            x.close()
            st = x.status_code
            if st in (404, 410) or st >= 500 or st in (403, 429):
                if attempt == 0: time.sleep(3); continue
            return u, {"status": st, "final": x.url if x.url != u else None}
        except requests.exceptions.SSLError as e:
            err = "SSLError: " + str(e)[:150]
        except requests.exceptions.ConnectionError as e:
            s = str(e)
            err = "DNS" if ("Name or service not known" in s or "NameResolutionError" in s or "getaddrinfo" in s) else "ConnectionError: " + s[-120:]
        except Exception as e:
            err = type(e).__name__
        if attempt == 0: time.sleep(3)
    return u, {"status": 0, "error": err}

urls = sorted(ext_from)
print(f"checking {len(urls)} outside links", flush=True)
with ThreadPoolExecutor(24) as ex:
    for u, st in ex.map(ext_check, urls):
        st["from"] = sorted(ext_from[u])[:4]; st["from_count"] = len(ext_from[u])
        result["external"][u] = st

for r in result["pages"].values():
    r.pop("ids", None); r.pop("res", None)
    r["links"] = len(r.get("links", []))
result["finished"] = dt.datetime.utcnow().isoformat() + "Z"
(OUT / f"{SITE}.json").write_text(json.dumps(result, indent=1, default=list))
print("done", len(result["pages"]), "pages", len(result["external"]), "outside links")
