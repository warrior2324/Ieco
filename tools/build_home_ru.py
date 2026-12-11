"""Russian homepage, generated from the English homepage (Dec 2026).
The English page is the source of truth for structure; tools/i18n_home_ru.json holds the Russian text.
Eligibility-form options keep their English value, so the server's fixed lists still match.
Usage: python3 tools/build_home_ru.py   (then: python3 tools/render_static.py ru/index.html <url>)"""
import re, json, os, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
en = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
old = open(os.path.join(ROOT, 'ru/index.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(ROOT, 'tools/i18n_home_ru.json'), encoding='utf-8'))
missing = []

# head: keep the Russian head (title, description, hreflang)
head = old[:old.index('</head>')]
body = en[en.index('</head>'):]
tpl_a, tpl_b = body.index('<template'), body.index('</template>')
tpl, js = body[tpl_a:tpl_b], body[tpl_b:]


def tr_text(m):
    raw = m.group(1)
    s = raw.strip()
    if not s or '{{' in s or not re.search('[A-Za-z]{2}', s):
        return m.group(0)
    if s in D:
        return '>' + raw.replace(s, D[s]) + '<'
    missing.append(s)
    return m.group(0)


# options first: keep the English value
tpl = re.sub(r'<option>([^<]+)</option>', lambda m: f'<option value="{m.group(1)}">{D.get(m.group(1), m.group(1))}</option>', tpl)
tpl = re.sub(r'>([^<>]+)<', tr_text, tpl)


def tr_attr(m):
    k, v = m.group(1), m.group(2)
    return f'{k}="{D.get(v, v)}"'


tpl = re.sub(r'(aria-label|placeholder|alt|title)="([^"]*)"', tr_attr, tpl)

# amounts in Russian notation, in text only
tpl = re.sub(r'>\$(\d+)(?:\.0)?M<', lambda m: f'>${m.group(1)} млн<', tpl)
tpl = tpl.replace('>$258M <', '>$258 млн <')

# language switch, links and assets
sw_ru = re.search(r'<div[^>]*><a href="[^"]*" lang="en".*?</div>', old).group(0)
tpl = re.sub(r'<div[^>]*><a href="[^"]*" lang="en".*?</div>', lambda m: sw_ru, tpl)
tpl = tpl.replace('href="portal/', 'href="../portal/').replace('src="assets/', 'src="../assets/').replace('url(assets/', 'url(../assets/')
js = js.replace('src="assets/', 'src="../assets/')
for a, b in [('7 September 2026', '7 сентября 2026'), ('17 August 2026', '17 августа 2026'), ('22 July 2026', '22 июля 2026'),
             ('Global Credit Builds Momentum', 'Глобальный кредит набирает обороты'), ('Commodity Finance Takes Shape', 'Сырьевое финансирование обретает форму'),
             ('Capital Targets Global Markets', 'Капитал нацелен на мировые рынки')]:
    js = js.replace(f"'{a}'", f"'{b}'")

out = head + body[:tpl_a].replace('src="assets/', 'src="../assets/') + tpl + js
out = out.replace('<html lang="en">', '<html lang="ru">')
open(os.path.join(ROOT, 'ru/index.html'), 'w', encoding='utf-8').write(out)
print('ru homepage built; missing:', len(set(missing)))
for x in sorted(set(missing)):
    print('  ', x)
