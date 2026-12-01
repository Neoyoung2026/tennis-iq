import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
items=[]
for name,domain in [('ATP','atptour.com'),('WTA','wtatennis.com'),('Australian Open','ausopen.com'),('Roland-Garros','rolandgarros.com'),('Wimbledon','wimbledon.com'),('US Open','usopen.org')]:
    try:
        url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':f'site:{domain} tennis when:7d','hl':'en-US','gl':'US','ceid':'US:en'})
        with urllib.request.urlopen(url,timeout=20) as r: root=ET.fromstring(r.read())
        for x in root.findall('./channel/item')[:8]:
            link=x.findtext('link','')
            if link.startswith('https://'): items.append(dict(title=x.findtext('title',''),url=link,date=x.findtext('pubDate',''),source=name))
    except Exception as e: print(name,e)
if not items: raise SystemExit('No headlines retrieved; preserving previous index')
Path(__file__).with_name('news.json').write_text(json.dumps({'updated':datetime.now(timezone.utc).isoformat(),'items':items},ensure_ascii=False),encoding='utf-8')
