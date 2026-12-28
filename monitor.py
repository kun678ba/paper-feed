"""Single curated feed for Paper-Feed. Run from the repository root."""
import os, json, re, time, html, urllib.request, urllib.error, urllib.parse
from pathlib import Path
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime, parsedate_to_datetime
import xml.etree.ElementTree as ET
import feedparser
import dedup
from topic_filter import electricity_carbon, screen
from get_RSS import load_config, match_entry, remove_illegal_xml_chars, MAX_ITEMS

home='https://github.com/kun678ba/paper-feed'
dc='{http://purl.org/dc/elements/1.1/}'
ET.register_namespace('dc',dc[1:-1])
sources=json.loads(Path('sources.json').read_text('utf8'))
queries=load_config('keywords.dat')
output=Path('filtered_feed.xml')
blocked=set()
def clean(s):
    return ' '.join(remove_illegal_xml_chars(html.unescape(re.sub(r'<[^>]*>',' ',s or ''))).split())
def norm(s):
    return re.sub(r'[\W_]+',' ',clean(s).casefold()).strip()
def matches(title,summary):
    words=norm(title+' '+summary)
    return match_entry({'title':words,'summary':''},queries) or bool(re.search(
        r'\b(?:pv|bess|vpps?|uhvdc|hvdc|lmp|p2p trading|agc|wpps?|res integration|cvar|opfs?|vreg|v2g|tso|discos?|scuc|sc ed)\b',words))

def is_selected(title, summary):
    return (matches(title, summary) and not screen(title)) or electricity_carbon(title)

def fetch(url):
    host=urllib.parse.urlsplit(url).hostname
    if host in blocked: raise ValueError('rate limit')
    req=urllib.request.Request(url,headers={'User-Agent':'Paper-Feed/1.0 (+'+home+')','Accept':'*/*'})
    try:
        with urllib.request.urlopen(req,timeout=45 if host=='api.crossref.org' else 18) as r:return r.read(9000000)
    except urllib.error.HTTPError as e:
        if e.code==429:blocked.add(host)
        raise
def alex(i):
    return ('https://api.openalex.org/works?filter=primary_location.source.issn:'+i+
        ',type:article&sort=publication_date:desc&per_page=100&select=doi,title,publication_date,primary_location,abstract_inverted_index')
def parse(i,name,url,raw):
    if 'openalex.org' in url:
        for x in json.loads(raw)['results']:
            source=x['primary_location']['source']
            if i not in (source['issn'] or []):continue
            index=x.get('abstract_inverted_index') or {}
            abstract=' '.join(w for _,w in sorted((pos,w) for w,ps in index.items() for pos in ps))
            yield x['title'],x['doi'],abstract
    elif 'crossref.org' in url:
        for x in json.loads(raw)['message']['items']:
            if i in x.get('ISSN',[]) and x.get('title'):
                yield x['title'][0],'https://doi.org/'+x['DOI'],x.get('abstract','')
    else:
        f=feedparser.parse(raw)
        expected='hess recent papers' if i=='1027-5606' else norm(name)
        if norm(f.feed.get('title','')) not in {expected,'sciencedirect publication '+expected,'wiley '+expected+' table of contents'}:
            raise ValueError('unexpected journal')
        for x in f.entries:
            url=x.get('link','').split('?')[0]
            if i=='1027-5606' and '/hess-' not in url.lower():continue
            if i=='0043-1397' and x.get('id','').startswith('10.'):url='https://doi.org/'+x.id
            summary=x.get('summary','')
            if 'sciencedirect.com' in url or summary.startswith('Water Resources Research,'):summary=''
            yield x.get('title'),url,summary
def read_source(i,name,url):
    cache=os.getenv('PAPER_FIXTURES')
    if cache:
        return list(parse(i,name,url,(Path(cache)/(i+'.data')).read_bytes())),'sample'
    urls=[url]
    if 'openalex.org' in url:
        since=(datetime.now(timezone.utc)-timedelta(days=14)).date().isoformat()
        urls.insert(0,f'https://api.crossref.org/journals/{i}/works?filter=from-created-date:{since},type:journal-article&rows=1000&select=DOI,title,ISSN,abstract,created')
    else:urls.append(alex(i))
    rows=[]; used=[]
    for u in urls:
        if rows and 'openalex.org' not in url:break
        host=urllib.parse.urlsplit(u).hostname
        try:
            a=list(parse(i,name,u,fetch(u)))
            if not a:raise ValueError('empty')
            used.append(host);rows.extend(a)
        except Exception as e: print(i,host,str(e)[:100])
        time.sleep(1)
    return rows,','.join(used)
def build():
    if len(sources)!=15 or not queries:raise RuntimeError('check configuration')
    root=ET.Element('rss',version='2.0')
    ch=ET.SubElement(root,'channel')
    for k,v in [('title','水风光预测、调度、电力市场与电碳协同精选'),('link',home),('description','15 本期刊 · Paper-Feed'),('language','en')]:
        ET.SubElement(ch,k).text=v
    history=dedup.load_history()
    old=ET.parse(output).find('channel')
    if old.findtext('link')!=home:raise ValueError('check feed ownership')
    items=old.findall('item')
    # An archived feed can be empty. Its publication history is still required.
    if not items and not (old.findtext('title') and old.findtext('description')):
        raise ValueError('Incomplete RSS channel')
    if any(not dedup.hashes(dedup.item_ids(x)) <= history for x in items):
        raise ValueError('RSS and publication history are inconsistent')
    pending={}; seen=history.copy(); miss=[]; counts=[]
    now=format_datetime(datetime.now(timezone.utc),usegmt=True)
    for i,(name,u) in sources.items():
        rows,via=read_source(i,name,u)
        valid=selected=0; links=set()
        for title,url,summary in rows:
            title=clean(title); summary=clean(summary)
            if not title or not url or not url.startswith('https://'):continue
            valid+=1
            if not is_selected(title, summary):
                if os.getenv('PAPER_FIXTURES'):miss.append(i+' '+title)
                continue
            if url.casefold() in links:continue
            links.add(url.casefold());selected+=1
            keys=dedup.identifiers(title,url)
            fingerprints=dedup.hashes(keys)
            if not keys or seen.intersection(fingerprints):continue
            el=ET.Element('item')
            for k,v in [('title',title),('link',url),('description',html.escape(name)),('pubDate',now),(dc+'source',name)]:
                ET.SubElement(el,k).text=v
            ET.SubElement(el,'guid',isPermaLink='false').text=url
            seen.update(fingerprints)
            pending[el]=fingerprints
            items.append(el)
        counts.append((name,via,valid,selected))
        print(i,via,valid,selected,flush=True)
        if not valid:print('::warning::No valid records for '+name)
    if not any(x[2] for x in counts):raise RuntimeError('All sources unavailable. Preserving feed.')
    if miss:Path(os.getenv('PAPER_FIXTURES'),'excluded.txt').write_text('\n'.join(miss),'utf8')
    items.sort(key=lambda x:parsedate_to_datetime(x.findtext('pubDate')),reverse=True)
    visible=items[:MAX_ITEMS]
    added=0
    for el in visible:
        if el in pending:
            history.update(pending[el])
            added+=1
    ch.extend(visible)
    ET.indent(root)
    data=ET.tostring(root,encoding='utf-8',xml_declaration=True)
    check=feedparser.parse(data)
    assert not check.bozo and len(check.entries)==min(len(items),MAX_ITEMS)
    if added:
        output.write_bytes(data)
        dedup.save_history(history)
    print('Added',added,'Total',len(check.entries))
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf8') as f:
            print('新增',added,'篇，订阅内共',len(check.entries),'篇。已核对永久推送历史。\n\n期刊 | 成功来源 | 读取 | 命中链接\n---|---|---:|---:',file=f)
            for n,s,a,b in counts: print(n,s or '抓取失败',a,b,sep=' | ',file=f)
if __name__=='__main__':build()
