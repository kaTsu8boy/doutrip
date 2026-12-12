import json, re, sys, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

KEYWORDS = ['十勝', '然別湖', 'サホロ', 'トマム', '帯広']
jp = re.compile(r'[぀-ヿ一-鿿]')
items = []
seen = set()
for kw in KEYWORDS:
    q = urllib.parse.quote(kw)
    url = f'https://news.google.com/rss/search?q={q}&hl=ja&gl=JP&ceid=JP:ja'
    try:
        data = urllib.request.urlopen(url, timeout=30).read()
    except Exception as e:
        print(f'{kw}: fetch failed {e}')
        continue
    root = ET.fromstring(data)
    for it in root.iter('item'):
        title = (it.findtext('title') or '').strip()
        link = (it.findtext('link') or '').strip()
        pub = it.findtext('pubDate') or ''
        date = ''
        if pub:
            try:
                date = parsedate_to_datetime(pub).astimezone(ZoneInfo('Asia/Tokyo')).strftime('%m/%d')
            except Exception:
                date = ''
        if title and link and jp.search(title) and title not in seen:
            seen.add(title)
            items.append({'title': title, 'url': link, 'date': date})
    if len(items) >= 15:
        break

items = items[:15]
if not items:
    print('0 items: news.jsonは差し替えない')
    sys.exit(0)

today = datetime.now(ZoneInfo('Asia/Tokyo')).strftime('%m/%d')
for n in items:
    n['fetched'] = today

with open('news.json', 'w', encoding='utf-8') as f:
    json.dump(items, f, ensure_ascii=False, indent=1)
print(f'{len(items)} items')
