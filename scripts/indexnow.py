"""Ping IndexNow (Bing, Yandex, Naver, Seznam) with every URL in the sitemap.

Free, needs no account. Runs after a build in the publish workflow; never fails it.
"""
import json, pathlib, re, urllib.request

KEY = "3a8a3a749891713393ed3f2544fd862d"
HOST = "ayoub-bnmr.github.io"
BASE = "https://" + HOST + "/arssi/"
ROOT = pathlib.Path(__file__).resolve().parent.parent

locs = lambda x: [m.strip() for m in re.findall(r"<loc>(.*?)</loc>", x, re.S)]
urls = [BASE]
sm = ROOT / "sitemap.xml"
if sm.exists():
    for u in locs(sm.read_text(encoding="utf-8")):
        if u.endswith(".xml"):
            child = ROOT / u.rsplit("/", 1)[-1]
            if child.exists():
                for v in locs(child.read_text(encoding="utf-8")):
                    if v not in urls:
                        urls.append(v)
        elif u not in urls:
            urls.append(u)

payload = {"host": HOST, "key": KEY, "keyLocation": "https://" + HOST + "/" + KEY + ".txt", "urlList": urls[:10000]}
req = urllib.request.Request("https://api.indexnow.org/indexnow",
                             data=json.dumps(payload).encode(),
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=40) as r:
        print("indexnow", len(urls), r.status)
except Exception as e:
    print("indexnow failed", e)
