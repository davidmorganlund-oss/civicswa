import json, requests
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
urls = [u.strip() for u in open("audit/urls.txt") if u.strip()]
def chk(u):
    try:
        r = requests.get(u, headers=UA, timeout=25, stream=True); r.close(); return u, r.status_code, r.url
    except Exception as e:
        return u, 0, repr(e)[:150]
with ThreadPoolExecutor(12) as ex:
    out = list(ex.map(chk, urls))
open("audit-results/urls.json", "w").write(json.dumps(out, indent=1))
