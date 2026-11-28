"""Temporary CI helper: check emergency-management links and scan seed pages.
Prints one JSON line per result (STATUS ... / SCAN ...)."""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urljoin
import requests

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 CivicsWA-linkcheck"}
HINT = re.compile(r"emergenc|alert|evacuat|zone|codered|everbridge|alertsense|myfreealerts|hyper-?reach|smart911|nixle|genasys|onsolve|notif|disaster|oem\b|tsunami|ready", re.I)
EM = re.compile(r"emergency|disaster|\boem\b|\bdem\b", re.I)

class A(HTMLParser):
    def __init__(s): super().__init__(); s.links=[]; s.cur=None; s.text=''
    def handle_starttag(s, t, at):
        if t=='a':
            d=dict(at); s.cur=d.get('href'); s.text=''
    def handle_data(s, d):
        if s.cur is not None: s.text+=d
    def handle_endtag(s, t):
        if t=='a' and s.cur is not None:
            s.links.append((s.cur, ' '.join(s.text.split())[:120])); s.cur=None

def get(u):
    try:
        r = requests.get(u, headers=UA, timeout=25, allow_redirects=True)
        return r.status_code, r.url, r.text if 'html' in r.headers.get('content-type','') else ''
    except requests.exceptions.SSLError:
        # Often an incomplete certificate chain that browsers repair; see if the page exists.
        try:
            r = requests.get(u, headers=UA, timeout=25, allow_redirects=True, verify=False)
            return r.status_code, r.url, 'SSL-CHAIN ' + (r.text if 'html' in r.headers.get('content-type','') else '')
        except Exception as e:
            return 0, u, 'SSLError+' + type(e).__name__
    except Exception as e:
        return 0, u, type(e).__name__

def status(item):
    c, final, body = get(item['url'])
    title = re.search(r'<title[^>]*>(.*?)</title>', body or '', re.S|re.I)
    return {**item, 'code': c, 'final': final, 'title': ' '.join(title.group(1).split())[:100] if title else (body if c==0 else '')}

def scan(seed, depth=0):
    c, final, body = get(seed['url'])
    out = [{'state':seed['state'],'county':seed['county'],'page':seed['url'],'code':c,'final':final}]
    if not body: return out
    p = A();
    try: p.feed(body)
    except Exception: pass
    hits=[]; follow=[]
    for href, text in p.links:
        if not href or href.startswith(('mailto:','tel:','javascript:','#')): continue
        full = urljoin(final, href)
        if HINT.search(href) or HINT.search(text):
            hits.append((full, text))
            if seed.get('deep') and depth==0 and (EM.search(text) or EM.search(href)) and full not in follow: follow.append(full)
    out[0]['hits']=sorted(set(hits))[:60]
    for f in follow[:4]:
        out += scan({**seed,'url':f,'deep':False}, 1)
    return out

d = json.load(open(sys.argv[1]))
with ThreadPoolExecutor(12) as ex:
    for r in ex.map(status, d['urls']): print('STATUS', json.dumps(r), flush=True)
    for rs in ex.map(scan, d['seeds']):
        for r in rs: print('SCAN', json.dumps(r), flush=True)
