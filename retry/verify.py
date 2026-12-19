import json, socket
from urllib.parse import urlsplit
import requests
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")
H = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}
urls = [u.strip() for u in open("retry/verify.txt") if u.strip()]
out = {}
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch()
    for u in urls:
        o = {}
        try:
            o["dns"] = sorted({a[4][0] for a in socket.getaddrinfo(urlsplit(u).hostname, 443)})
        except Exception as e:
            o["dns"] = repr(e)[:80]
        try:
            r = requests.get(u, headers=H, timeout=30)
            o["requests"] = [r.status_code, r.url, r.headers.get("content-type", ""), r.text[:300]]
        except Exception as e:
            o["requests"] = [0, repr(e)[:200]]
        if o["requests"][0] != 200:
            ctx = br.new_context(); pg = ctx.new_page()
            try:
                resp = pg.goto(u, timeout=30000, wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
                o["browser"] = [resp.status if resp else 0, pg.url, pg.title()[:100]]
            except Exception as e:
                o["browser"] = [0, repr(e)[:200]]
            ctx.close()
        out[u] = o
        json.dump(out, open("retry/verify.json", "w"), indent=1)
    br.close()
