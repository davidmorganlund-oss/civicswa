"""Look for each agency on the meeting platforms the engine can read, at the
platform's own address (not the agency's walled site). Plain requests only."""
import json
from concurrent.futures import ThreadPoolExecutor
import requests
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Civics link check (BarNone nonprofit civic calendar)"}
P = {
 "legistar":   "https://webapi.legistar.com/v1/{s}/bodies",
 "civicclerk": "https://{s}.api.civicclerk.com/v1/Events?$top=3&$orderby=startDateTime%20desc",
 "primegov":   "https://{s}.primegov.com/api/v2/PublicPortal/ListUpcomingMeetings",
 "escribe":    "https://pub-{s}.escribemeetings.com/",
 "iqm2":       "https://{s}.iqm2.com/Citizens/Calendar.aspx",
 "civicweb":   "https://{s}.civicweb.net/Portal/",
 "municode":   "https://{s}.municodemeetings.com/",
 "granicus":   "https://{s}.granicus.com/ViewPublisher.php?view_id=1",
 "boarddocs":  "https://go.boarddocs.com/{st}/{s}/Board.nsf/Public",
 "diligent":   "https://{s}.community.highbond.com/Portal/",
}
ag = json.load(open("retry/agencies.json"))
jobs = []
for a in ag:
    for s in a["slugs"]:
        for p, t in P.items():
            jobs.append((a["host"], p, t.format(s=s, st=a["state"])))
def go(j):
    h, p, u = j
    try:
        r = requests.get(u, headers=UA, timeout=15, allow_redirects=True)
        return [h, p, u, r.status_code, r.url, r.text[:400]]
    except Exception as e:
        return [h, p, u, 0, "", repr(e)[:120]]
with ThreadPoolExecutor(40) as ex:
    res = list(ex.map(go, jobs))
json.dump([r for r in res if r[3] == 200], open("retry/tenants.json", "w"), indent=0)
print(len(jobs), sum(r[3] == 200 for r in res))
