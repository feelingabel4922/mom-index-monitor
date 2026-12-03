import datetime as dt, json, urllib.request, pathlib, re, html
from html.parser import HTMLParser
class Visible(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'): self.skip+=1
    def handle_endtag(self,tag):
        if tag in ('script','style'): self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip and data.strip(): self.parts.append(data.strip())
now=dt.datetime.now(dt.timezone.utc)
urls={s:'https://stocktwits.com/symbol/'+s for s in ('ANT','GLD','SPCX','NVDA')}
urls['xueqiu']='https://ai.xueqiu.com/hot/stock'
report={'retrieved_at':now.isoformat(),'sources':{},'mom_index':None,'M0_M5':None,'scope':'Public page evidence only; not live verified; no paid API'}
for key,url in urls.items():
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=12) as r:
            raw=r.read(4000000).decode('utf-8','replace')
            headers={k:r.headers.get(k) for k in ('Date','Age','Last-Modified')}
        p=Visible(); p.feed(raw)
        visible=' '.join(p.parts)
        title=re.search(r'<title[^>]*>(.*?)</title>',raw,re.I|re.S)
        patterns=[r'(?i)\b(?:retail sentiment|sentiment score|message volume|watchers|followers|bullish|bearish|extremely bullish|extremely bearish)\b',r'热度|热股|英伟达|Anthropic|SpaceX|黄金']
        evidence=[]
        for pattern in patterns:
            for m in re.finditer(pattern,visible):
                snippet=visible[max(0,m.start()-55):m.end()+80]
                if snippet not in evidence: evidence.append(snippet)
                if len(evidence)>=24: break
            if len(evidence)>=24: break
        report['sources'][key]={'url':url,'status':'page_fetched','title':html.unescape(title.group(1)) if title else None,'http_headers':headers,'evidence':evidence,'sentiment':None,'note':'Unvalidated visible text excerpts; no inferred score; HTTP date is not metric timestamp'}
    except Exception as e:
        report['sources'][key]={'url':url,'status':'failed','error':str(e)}
p=pathlib.Path('data'); p.mkdir(exist_ok=True)
(p/'latest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
history=p/'history.jsonl'
lines=history.read_text(encoding='utf-8').splitlines() if history.exists() else []
lines.append(json.dumps(report,ensure_ascii=False))
history.write_text('\n'.join(lines[-240:])+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
