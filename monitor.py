import datetime, json, urllib.request, pathlib, re, html
urls = {s: 'https://stocktwits.com/symbol/'+s for s in ('ANT','GLD','SPCX','NVDA')}
urls['xueqiu']='https://ai.xueqiu.com/hot/stock'
report={'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sources':{},'mom_index':None,'M0_M5':None}
for key,url in urls.items():
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=12) as r:
            raw=r.read(2000000).decode('utf-8','replace')
        title=re.search(r'<title[^>]*>(.*?)</title>',raw,re.I|re.S)
        report['sources'][key]={'url':url,'status':'page_fetched','title':html.unescape(title.group(1)) if title else None,'sentiment':None,'note':'Metadata only; no verified sentiment or samples'}
    except Exception as e:
        report['sources'][key]={'url':url,'status':'failed','error':str(e)}
pathlib.Path('data').mkdir(exist_ok=True)
pathlib.Path('data/latest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
