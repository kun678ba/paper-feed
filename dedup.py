"""Stable identifiers for articles published to the curated RSS feed."""
import hashlib
import html
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit, parse_qsl, urlencode

HISTORY = Path('published.sha256')


def identifiers(title, url='', doi=''):
    result = set()
    text = re.sub(r'</?[a-zA-Z][^>]*>', '', html.unescape(title or ''))
    text = unicodedata.normalize('NFKC', text).casefold().replace('&', ' and ')
    title_key = re.sub(r'[\W_]+', '', text)
    if title_key:
        result.add('title:' + title_key)
    for raw in (doi, url):
        raw = html.unescape(raw or '').strip()
        if not raw:
            continue
        try:
            parts = urlsplit(raw)
        except ValueError:
            continue
        path = unquote(parts.path).rstrip('/')
        d = re.search(r'\b10\.\d{4,9}/[^\s]+', path, re.I)
        if d:
            result.add('doi:' + d.group().casefold())
        host = (parts.hostname or '').lower().removeprefix('www.')
        if not host or not path or parts.scheme not in ('http', 'https'):
            continue
        if host.endswith(('sciencedirect.com', 'elsevier.com')):
            pii = re.search(r'/pii/([a-z0-9().-]+)', path, re.I)
            if pii:
                result.add('pii:' + re.sub('[^a-z0-9]', '', pii[1].lower()))
        if host.endswith('ieee.org'):
            number = re.search(r'/document/(\d+)', path)
            if number:
                result.add('ieee:' + number[1])
        if host not in ('doi.org','dx.doi.org'):
            query = sorted((k,v) for k,v in parse_qsl(parts.query)
                           if not k.lower().startswith(('utm_', 'dgcid', 'via', 'referrer')))
            result.add('url:' + host + path + ('?' + urlencode(query) if query else ''))
    return result


def item_ids(item):
    return identifiers(item.findtext('title'), item.findtext('link'), item.findtext('guid'))


def hashes(keys):
    return {hashlib.sha256(k.encode()).hexdigest() for k in keys}


def load_history(path=HISTORY):
    rows = path.read_text('ascii').splitlines()
    if not rows or any(not re.fullmatch('[0-9a-f]{64}', x) for x in rows):
        raise ValueError('Missing or invalid publication history')
    return set(rows)


def save_history(keys, path=HISTORY):
    path.write_bytes(('\n'.join(sorted(keys)) + '\n').encode('ascii'))
