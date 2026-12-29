import json, re, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NEWS = ROOT / "news.json"
STATUS = ROOT / "news_status.json"
SOURCES = [
    ("ATP", "atptour.com"), ("WTA", "wtatennis.com"),
    ("Australian Open", "ausopen.com"), ("Roland-Garros", "rolandgarros.com"),
    ("Wimbledon", "wimbledon.com"), ("US Open", "usopen.org")
]
NOISE = re.compile(r"\b(shop|store|merchandise|museum|tickets|newsletter|sign.?up|booking|slamtracker|hospitality|gift|insider|merch|privacy|official website|golf|football|cricket)\b", re.I)

def parse_date(raw):
    try:
        value = parsedate_to_datetime(raw)
        return (value if value.tzinfo else value.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
    except Exception:
        return None

def category(title):
    low = title.lower()
    if any(x in low for x in ("beat", "defeat", "win", "final", "match", "davis cup")): return "match"
    if any(x in low for x in ("ranking", "player", "injury", "comeback", "coach")): return "player"
    if any(x in low for x in ("draw", "schedule", "wildcard", "wild card", "tournament")): return "tournament"
    return "news"

def translate(title):
    # Best-effort public endpoint; English original is always retained.
    params = urllib.parse.urlencode({"client":"gtx","sl":"en","tl":"zh-CN","dt":"t","q":title})
    req = urllib.request.Request("https://translate.googleapis.com/translate_a/single?"+params,
                                 headers={"User-Agent":"Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=7) as response:
            data = json.loads(response.read().decode("utf-8"))
        result = "".join(part[0] for part in (data[0] or []) if part and part[0]).strip()
        if result: return result
    except Exception:
        pass
    # Public English headlines only. Avoid sending oversized queries.
    if len(title.encode()) <= 500:
        params = urllib.parse.urlencode({"q":title,"langpair":"en|zh-CN"})
        try:
            with urllib.request.urlopen("https://api.mymemory.translated.net/get?"+params, timeout=5) as response:
                data = json.load(response)
            if str(data.get("responseStatus")) == "200":
                return data["responseData"]["translatedText"].strip()
        except Exception:
            pass
    return ""

TOPICS = {
    "ATP": '"ATP Tour"',
    "WTA": '"WTA"',
    "Australian Open": '"Australian Open"',
    "Roland-Garros": '("Roland Garros" OR "French Open")',
    "Wimbledon": '"Wimbledon"',
    "US Open": '("US Open" OR "U.S. Open")',
}

def fetch(name, domain, supplement=False):
    query = TOPICS[name] + " tennis -golf -cricket -football" if supplement else "site:" + domain
    days = 30 if supplement else 7
    params = urllib.parse.urlencode({"q":f"{query} when:{days}d -shop -store -tickets -museum -newsletter",
                                     "hl":"en-US","gl":"US","ceid":"US:en"})
    req = urllib.request.Request("https://news.google.com/rss/search?"+params,
                                 headers={"User-Agent":"TennisIQ/2.3"})
    with urllib.request.urlopen(req, timeout=18) as response:
        root = ET.fromstring(response.read())
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    rows = []
    for node in root.findall("./channel/item"):
        title = (node.findtext("title") or "").strip()
        url = (node.findtext("link") or "").strip()
        raw_date = node.findtext("pubDate") or ""
        dt = parse_date(raw_date)
        if not title or not url.startswith("https://") or NOISE.search(title): continue
        if not dt or dt < cutoff or dt > datetime.now(timezone.utc): continue
        publisher = (node.findtext("source") or "").strip()
        if supplement and not publisher: continue
        headline = title.rsplit(" - ", 1)[0]
        if len(headline.split()) < 4 or re.search(r"\b(myWimbledon|Britannica|NCAA|college|university|Nittany Lions|scholarships|day schedule)\b",title,re.I):
            continue
        if supplement:
            topic = {
                "Australian Open":r"Australian Open|Aussie Open|AO 202[0-9]",
                "Roland-Garros":r"Roland.Garros|French Open",
                "Wimbledon":r"Wimbledon",
                "US Open":r"U[.]?S[.]? Open",
                "WTA":r"\bWTA\b|women.s tennis",
                "ATP":r"\bATP\b",
            }
            if not re.search(topic[name],headline,re.I): continue
        rows.append({"title_en":title,"title_zh":"","translation_status":"pending",
                     "url":url,"published_at":dt.isoformat() if dt else "",
                     "date":dt.strftime("%Y-%m-%d %H:%M UTC") if dt else raw_date,
                     "source":name,"publisher":publisher or domain,"category":category(title)})
        if len(rows) == 24: break
    return rows

def main():
    now = datetime.now(timezone.utc).isoformat()
    unique, ok, failed = [], [], []
    for name, domain in SOURCES:
        found = {}
        for supplement in (False, True):
            try:
                for row in fetch(name, domain, supplement):
                    headline = row["title_en"].rsplit(" - ", 1)[0]
                    key = re.sub(r"\W+", "", headline.lower())
                    if key:
                        found.setdefault(key, row)
            except Exception as exc:
                failed.append({"name":name,"error":str(exc)[:200]})
                print(f"[WARN] {name}: {exc}")
            if len(found) >= 4:
                break
        selection = sorted(found.values(), key=lambda x:x["published_at"], reverse=True)[:6]
        unique.extend(selection)
        if selection:
            ok.append({"name":name,"count":len(selection)})
        elif not any(f["name"] == name for f in failed):
            failed.append({"name":name,"error":"No recent headlines"})
        print(f"{name}: {len(selection)}")
    unique.sort(key=lambda x:x["published_at"], reverse=True)
    if not unique:
        status = {"status":"failed","updated_at":now,"item_count":0,"translated_count":0,
                  "successful_sources":ok,"failed_sources":failed,
                  "message":"No fresh headlines retrieved; retaining previous news."}
        STATUS.write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding="utf-8")
        raise SystemExit("No fresh headlines; previous news.json retained")
    translated = 0
    for row in unique:
        zh = translate(row["title_en"])
        if zh:
            row["title_zh"] = zh
            row["translation_status"] = "translated"
            translated += 1
        time.sleep(0.12)
    state = "partial" if failed else "complete"
    NEWS.write_text(json.dumps({"schema_version":2,"updated_at":now,"status":state,"items":unique},
                               ensure_ascii=False,indent=2),encoding="utf-8")
    status = {"status":state,"updated_at":now,"item_count":len(unique),
              "translated_count":translated,"translation_pending":len(unique)-translated,
              "successful_sources":ok,"failed_sources":failed,
              "message":"Some sources failed; successful sources were published." if failed else "All sources checked."}
    STATUS.write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(status,ensure_ascii=False))

if __name__ == "__main__": main()

