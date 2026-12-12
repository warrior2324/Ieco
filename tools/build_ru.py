"""Russian pages generated from the English pages (Dec 2026).
The English page is the source of truth for structure. Russian text comes from tools/i18n_home_ru.json
(shared dictionary for every page). Form options keep their English value so the server lists still match.
The Russian <head> (title, description, hreflang) of the existing Russian page is kept.

Usage: python3 tools/build_ru.py what-we-do.html [--missing]
For pages with a <template>, run tools/render_static.py on the Russian page afterwards."""
import re, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = sys.argv[1]
DPATH = os.path.join(ROOT, 'tools/i18n_home_ru.json')
D = json.load(open(DPATH, encoding='utf-8'))
en = open(os.path.join(ROOT, PAGE), encoding='utf-8').read()
ru_path = os.path.join(ROOT, 'ru', PAGE)
old = open(ru_path, encoding='utf-8').read()
missing = []
depth = PAGE.count('/')            # insight/x.html → 1
UP = '../' * (depth + 1)            # from ru/<page> back to the site root


def tr_text(m):
    raw = m.group(1)
    s = raw.strip()
    if not s or '{{' in s or not re.search('[A-Za-z]{2}', s):
        return m.group(0)
    if s in D:
        return '>' + raw.replace(s, D[s]) + '<'
    missing.append(s)
    return m.group(0)


def translate(part):
    part = re.sub(r'<option>([^<]+)</option>', lambda m: f'<option value="{m.group(1)}">{D.get(m.group(1), m.group(1))}</option>', part)
    # leave script and style bodies alone
    chunks = re.split(r'(<script[\s\S]*?</script>|<style[\s\S]*?</style>)', part)
    for i in range(0, len(chunks), 2):
        c = re.sub(r'>([^<>]+)<', tr_text, chunks[i])
        def attr(m):
            v = m.group(2)
            if v in D:
                return f'{m.group(1)}="{D[v]}"'
            if re.search('[A-Za-z]{3}', v) and ' ' in v and m.group(1) in ('aria-label', 'placeholder', 'alt', 'title'):
                missing.append(v)
            return m.group(0)
        c = re.sub(r'(aria-label|placeholder|alt|title|data-desc|data-next|data-err|data-fail|data-detail)="([^"]*)"', attr, c)
        chunks[i] = c
    return ''.join(chunks)


head = old[:old.index('</head>')]
body = translate(en[en.index('</head>'):])
# language switch from the Russian page
sw = re.search(r'<div[^>]*><a href="[^"]*" lang="en".*?</div>', old)
if sw:
    body = re.sub(r'<div[^>]*><a href="[^"]*" lang="en".*?</div>', lambda m: sw.group(0), body)
# paths: assets and the portal live at the root; Russian pages sit beside each other
body = re.sub(r'(src|href)="(assets/|portal/)', lambda m: f'{m.group(1)}="{UP}{m.group(2)}', body)
body = body.replace('url(assets/', f'url({UP}assets/')
body = re.sub(r'(src|href)="(\.\./)+(assets/|portal/)', lambda m: f'{m.group(1)}="{UP}{m.group(3)}', body) if depth else body
body = re.sub(r'>\$(\d+)\.([1-9])M<', lambda m: f'>${m.group(1)},{m.group(2)} млн<', body)
body = re.sub(r'>\$(\d+)(?:\.0)?M<', lambda m: f'>${m.group(1)} млн<', body).replace('>$258M <', '>$258 млн <')
out = head + body
out = re.sub(r'<html lang="en">', '<html lang="ru">', out)
if '--missing' in sys.argv:
    u = []
    [u.append(x) for x in missing if x not in u]
    json.dump(u, open('/tmp/ru_missing.json', 'w'), ensure_ascii=False, indent=0)
    print(len(u), 'missing written to /tmp/ru_missing.json')
else:
    open(ru_path, 'w', encoding='utf-8').write(out)
    print('built ru/' + PAGE, '· missing', len(set(missing)))
