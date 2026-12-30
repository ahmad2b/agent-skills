"""Scan Common Crawl captures of a domain for email addresses and name mentions.

Usage: python3 -I cc_scan.py <domain> <name-regex> [max_pages] > out.txt 2> progress.txt
Email hits print as they are found (lines starting EMAIL); a summary prints at the end.
"""
import gzip, json, re, sys, time, urllib.request

domain, name_re, max_pages = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 400
UA = {"User-Agent": "cc-research-script/0.1"}


def get(url, headers=None, tries=3):
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={**UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            if t == tries - 1:
                print("  fail", url[:90], e, file=sys.stderr)
            time.sleep(3 * (t + 1))
    return b""


INDEXES = [c["id"] for c in json.loads(get("https://index.commoncrawl.org/collinfo.json", tries=5) or b"[]")][:8]
if not INDEXES:
    sys.exit("could not read the Common Crawl index list; try again later")

records = {}
for idx in INDEXES:
    for pattern in (f"{domain}/*", f"*.{domain}"):
        body = get(f"https://index.commoncrawl.org/{idx}-index?url={pattern}&output=json&limit=10000")
        for line in body.decode(errors="ignore").splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("status") != "200" or "html" not in d.get("mime", ""):
                continue
            key = d["url"].split("?")[0].split("#")[0].rstrip("/")
            records.setdefault(key, d)  # newest index first, so first seen = newest
        time.sleep(1)
print(f"unique html pages: {len(records)}", file=sys.stderr)

email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]*" + re.escape(domain.split(".")[0]) + r"[A-Za-z0-9.-]*\.[a-z]{2,}")
name_pat = re.compile(name_re, re.I)
emails, name_hits = {}, []

# Prioritise likely-useful pages, then the rest.
prio = re.compile(r"press|news|media|team|about|contact|ceo|leader|announce|blog|partner|career|legal|privacy|terms", re.I)
urls = sorted(records, key=lambda u: 0 if prio.search(u) else 1)[:max_pages]
for i, u in enumerate(urls):
    d = records[u]
    off, ln = int(d["offset"]), int(d["length"])
    raw = get("https://data.commoncrawl.org/" + d["filename"], {"Range": f"bytes={off}-{off + ln - 1}"})
    try:
        text = gzip.decompress(raw).decode("utf-8", errors="ignore")
    except Exception:
        continue
    for e in set(email_re.findall(text)):
        if e.lower() not in emails:
            emails[e.lower()] = u
            print("EMAIL", e.lower(), "<-", u, flush=True)  # printed as found, so a stopped run keeps its results
    for m in name_pat.finditer(text):
        s = max(0, m.start() - 150)
        name_hits.append((u, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text[s:m.end() + 150]))))
    if i % 50 == 0:
        print(f"  scanned {i}/{len(urls)}", file=sys.stderr, flush=True)
    time.sleep(0.3)

print("== EMAILS ==")
for e, u in sorted(emails.items()):
    print(e, "<-", u)
print("== NAME HITS ==")
seen = set()
for u, ctx in name_hits:
    if u in seen:
        continue
    seen.add(u)
    print(u, "::", ctx[:300])
