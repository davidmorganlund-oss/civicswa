"""Retry outside links the Dec 19 audit could not read, from a GitHub runner.
Pass 1: requests with a plain browser User-Agent (2 tries).
Pass 2: anything still failing is opened in real Chromium (Playwright).
Pass 3: for DNS/connection/SSL failures, diagnose (DNS answer, cert details) and try
        scheme/www variants. Nothing here disguises the client or rotates addresses."""
import json, socket, ssl, sys, time
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
H = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
     "Accept-Language": "en-US,en;q=0.9"}
failed = json.load(open("retry/failed.json"))
SHARD, N = int(sys.argv[1]), int(sys.argv[2])
failed = {u: v for i, (u, v) in enumerate(sorted(failed.items())) if i % N == SHARD}
OUT = f"retry/results-{SHARD}.json"

def get(u):
    last = None
    for i in range(2):
        try:
            r = requests.get(u, headers=H, timeout=30, stream=True, allow_redirects=True)
            r.close()
            return {"status": r.status_code, "final": r.url, "server": r.headers.get("server", ""),
                    "cf": "cf-ray" in r.headers}
        except Exception as e:
            last = {"status": 0, "error": repr(e)[:200]}
            time.sleep(3)
    return last

def diag(u):
    host = urlsplit(u).hostname
    d = {}
    try:
        d["dns"] = sorted({a[4][0] for a in socket.getaddrinfo(host, 443)})
    except Exception as e:
        d["dns"] = "NXDOMAIN/" + repr(e)[:80]
        return d
    try:  # diagnose only: read the certificate without trusting it
        ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((host, 443), timeout=15) as s:
            with ctx.wrap_socket(s, server_hostname=host) as t:
                der = t.getpeercert(binary_form=True)
        from cryptography import x509
        c = x509.load_der_x509_certificate(der)
        try:
            names = c.extensions.get_extension_for_class(x509.SubjectAlternativeName).value.get_values_for_type(x509.DNSName)
        except Exception:
            names = []
        d["cert"] = {"subject": c.subject.rfc4514_string(), "issuer": c.issuer.rfc4514_string(),
                     "not_after": c.not_valid_after_utc.isoformat(), "names": names[:10]}
    except Exception as e:
        d["cert"] = repr(e)[:150]
    variants = []
    for scheme in ("https", "http"):
        for h in {host, host[4:] if host.startswith("www.") else "www." + host}:
            variants.append(f"{scheme}://{h}/")
    d["variants"] = {v: get(v) for v in variants[:4]}
    return d

res = {}
import atexit
with ThreadPoolExecutor(16) as ex:
    for u, r in zip(failed, ex.map(get, list(failed))):
        res[u] = {"before": failed[u], "requests": r}

still = [u for u, v in res.items() if (v["requests"] or {}).get("status") != 200]
print("pass1 still failing", len(still), file=sys.stderr)

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch()
    for u in still:
        ctx = br.new_context()
        pg = ctx.new_page()
        try:
            resp = pg.goto(u, timeout=25000, wait_until="domcontentloaded")
            pg.wait_for_timeout(2500)  # let an interstitial finish if it is a plain JS redirect
            res[u]["browser"] = {"status": resp.status if resp else 0, "final": pg.url,
                                 "title": (pg.title() or "")[:100]}
        except Exception as e:
            res[u]["browser"] = {"status": 0, "error": repr(e)[:200]}
        ctx.close()
        json.dump(res, open(OUT, "w"), indent=1)
    br.close()

for u in still:
    b = res[u].get("browser", {})
    r = res[u]["requests"] or {}
    if r.get("status") == 0 and b.get("status", 0) == 0:
        res[u]["diag"] = diag(u)

json.dump(res, open(OUT, "w"), indent=1)
