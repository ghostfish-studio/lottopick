import datetime as dt
import json
from pathlib import Path
from urllib.request import Request, urlopen

path = Path('results.json')
data = json.loads(path.read_text())
now = dt.datetime.now(dt.timezone(dt.timedelta(hours=9)))
day = now.date() - dt.timedelta(days=(now.weekday()-5)%7)
if now.date() == day and now.hour < 21:
    day -= dt.timedelta(days=7)
latest = 1 + (day-dt.date(2002,12,7)).days//7
for r in range(max(1,latest-4),latest+1):
    if str(r) in data:
        continue
    expected = (dt.date(2002,12,7)+dt.timedelta(weeks=r-1)).isoformat()
    for url in [f'https://www.dhlottery.co.kr/lt645/selectPstLt645InfoNew.do?srchDir=center&srchLtEpsd={r}',f'https://www.dhlottery.co.kr/common.do?method=getLottoNumber&drwNo={r}']:
        try:
            req = Request(url, headers={'User-Agent':'Mozilla/5.0','Accept':'application/json','Referer':'https://www.dhlottery.co.kr/'})
            with urlopen(req, timeout=20) as response:
                j=json.load(response)
            item=next((x for x in j.get('data',{}).get('list',[]) if int(x['ltEpsd'])==r),j)
            modern='ltEpsd' in item
            assert int(item['ltEpsd' if modern else 'drwNo'])==r
            assert str(item['ltRflYmd' if modern else 'drwNoDate']).replace('-','')==expected.replace('-','')
            n=[int(item[f'tm{i}WnNo' if modern else f'drwtNo{i}']) for i in range(1,7)]
            b=int(item['bnsWnNo' if modern else 'bnusNo'])
            assert len(set(n+[b]))==7 and all(1<=x<=45 for x in n+[b])
            data[str(r)]={'day':expected,'n':sorted(n),'b':b}
            break
        except Exception as e:
            print(f'{r}: {e}')
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if str(latest) not in data:
    raise SystemExit('Latest draw unavailable; retry later')
