"""Insight, editorial edition (11 Dec 2026): a featured story, a filterable library by theme, reading times,
and a subscription band. Article pages gain a meta bar, a drop cap and related reading.
Usage: python3 tools/build_insight.py [en|ru]"""
import re, sys, glob, os, math, html

LANG = sys.argv[1] if len(sys.argv) > 1 else 'en'
ROOT = 'ru/' if LANG == 'ru' else ''
UP = '../' if LANG == 'ru' else ''

THEME = {
    'policy-rates-move-higher': 'policy', 'central-bank-response': 'policy',
    'global-credit-builds-momentum': 'credit', 'local-currency-financing-gains-momentum': 'credit', 'capital-targets-global-markets': 'credit',
    'energy-prices-reshape-markets': 'commod', 'commodity-finance-takes-shape': 'commod', 'precious-metals-pull-back-as-risk-appetite-strengthens': 'commod',
    'capital-discovers-central-asia': 'em', 'emerging-fintech-funding': 'em', 'global-markets-rally-at-start-of-year': 'markets',
}
L = {
    'en': dict(all='All', themes={'policy': 'Monetary policy', 'credit': 'Credit and funding', 'commod': 'Commodities and energy', 'em': 'Emerging markets', 'markets': 'Global markets'},
               desc={'all': 'Every commentary, newest first.', 'policy': 'Rate decisions, inflation and their effect on the cost of capital.', 'credit': 'Private credit, bank funding and local currency structures.',
                     'commod': 'Price trends, trade flows and commodity finance.', 'em': 'Capital flows, reform and investment across frontier economies.', 'markets': 'How global asset prices are moving, and why.'},
               latest='Latest commentary', read='Read the commentary', mins='{n} min read', also='Also recent', lib_eb='The library', lib_h='The I’ECO view on markets',
               lib_p='Monthly commentary on the forces that shape the cost and availability of capital. Choose a theme to narrow the list.',
               sub_eb='Subscribe', sub_h='I’ECO Insight, every month', sub_p='Our commentary sent to you as soon as it is published. No more than one email a month, and you can ask us to stop at any time.',
               f_first='First name', f_last='Last name', f_org='Organisation', f_mail='Work email', f_btn='Subscribe', f_ok='Thank you. You will receive the next commentary as soon as it is published.',
               consent='I agree that I’ECO may use these details to send me Insight, in line with the', privacy='Privacy Policy',
               err='Please complete every field and confirm your consent.', fail='We could not subscribe you. Please email service@iecoinfo.com.',
               prev='Previous', next='Next', allins='All insight', related='Related reading', months=None),
    'ru': dict(all='Все', themes={'policy': 'Денежно-кредитная политика', 'credit': 'Кредит и финансирование', 'commod': 'Сырьё и энергетика', 'em': 'Развивающиеся рынки', 'markets': 'Мировые рынки'},
               desc={'all': 'Все обзоры, от новых к старым.', 'policy': 'Решения по ставкам, инфляция и их влияние на стоимость капитала.', 'credit': 'Частный кредит, банковское фондирование и структуры в местной валюте.',
                     'commod': 'Ценовые тренды, торговые потоки и сырьевое финансирование.', 'em': 'Потоки капитала, реформы и инвестиции в экономиках фронтира.', 'markets': 'Как движутся цены мировых активов и почему.'},
               latest='Последний обзор', read='Читать обзор', mins='{n} мин чтения', also='Также недавно', lib_eb='Библиотека', lib_h='Взгляд I’ECO на рынки',
               lib_p='Ежемесячные обзоры факторов, определяющих стоимость и доступность капитала. Выберите тему, чтобы сузить список.',
               sub_eb='Подписка', sub_h='I’ECO Insight каждый месяц', sub_p='Наши обзоры приходят к вам сразу после публикации. Не чаще одного письма в месяц, и вы можете попросить нас прекратить рассылку в любой момент.',
               f_first='Имя', f_last='Фамилия', f_org='Организация', f_mail='Рабочий email', f_btn='Подписаться', f_ok='Спасибо. Следующий обзор придёт вам сразу после публикации.',
               consent='Я согласен(-на), что I’ECO может использовать эти данные для рассылки Insight в соответствии с', privacy='Политикой конфиденциальности',
               err='Пожалуйста, заполните все поля и подтвердите согласие.', fail='Не удалось оформить подписку. Пожалуйста, напишите на service@iecoinfo.com.',
               prev='Предыдущий', next='Следующий', allins='Все обзоры', related='Читайте также', months=None),
}[LANG]


def strip(x):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip()


# ---------------------------------------------------------------- collect articles
arts = []
for f in glob.glob(ROOT + 'insight/*.html'):
    s = open(f, encoding='utf-8').read()
    slug = os.path.basename(f)[:-5]
    body = s[:s.index('<template')] if '<template' in s else s
    title = strip(re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S).group(1))
    hero = body[body.index('id="top"'):body.index('</section>', body.index('id="top"'))]
    hero_txt = [strip(x) for x in re.findall(r'<(?:div|p)[^>]*>([^<]{4,})</(?:div|p)>', hero)]
    art = body[body.index('id="article"'):]
    art = art[:art.index('</section>')]
    img = re.search(r'src="(?:\.\./)+(assets/news/[^"]+)"', art).group(1)
    paras = [strip(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', art, re.S)]
    words = sum(len(p.split()) for p in paras)
    arts.append(dict(slug=slug, title=title, hero=hero_txt, img=img, stand=paras[0], words=words, mins=max(2, math.ceil(words / 200)), path=f))
# date and category label from each page's hero: the line that contains a year is the date line
for a in arts:
    date = ''
    for t in a['hero']:
        m = re.search(r'\d{1,2} \S+ 20\d\d', t)
        if m:
            date = m.group(0); break
    a['date'] = date
    a['label'] = L['themes'][THEME[a['slug']]]
MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
MONTHS_RU = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']


def dkey(d):
    m = re.match(r'(\d{1,2}) (\S+) (20\d\d)', d)
    if not m:
        return 0
    mon = m.group(2)
    mi = (MONTHS_EN.index(mon) if mon in MONTHS_EN else MONTHS_RU.index(mon) if mon in MONTHS_RU else 0)
    return int(m.group(3)) * 400 + mi * 32 + int(m.group(1))


arts.sort(key=lambda a: -dkey(a['date']))
mins = lambda a: L['mins'].format(n=a['mins'])

# ---------------------------------------------------------------- the index page
P = ROOT + 'insight.html'
s = open(P, encoding='utf-8').read()
f0, rest = arts[0], arts[1:]
featured = f"""<section id="articles" class="in-feat" style="background: #FFFFFF">
<div class="in-wrap">
<a class="in-hero" href="insight/{f0['slug']}.html"><figure class="in-img"><img src="{UP}{f0['img']}" alt="" loading="eager"><span class="in-tag">{f0['label']}</span></figure>
<div class="in-ht"><div class="in-eb">{L['latest']}</div><h2>{f0['title']}</h2><p>{f0['stand']}</p><div class="in-meta"><span>{f0['date']}</span><span>{mins(f0)}</span></div><span class="in-btn">{L['read']}</span></div></a>
<div class="in-also"><div class="in-eb">{L['also']}</div>{''.join(f'<a href="insight/{a["slug"]}.html" class="in-row"><img src="{UP}{a["img"]}" alt="" loading="lazy"><div><span class="in-cat">{a["label"]}</span><b>{a["title"]}</b><em>{a["date"]} · {mins(a)}</em></div></a>' for a in rest[:3])}</div>
</div>
</section>"""
chips = [('all', L['all'])] + [(k, v) for k, v in L['themes'].items()]
cards = ''.join(f'<li class="in-card" data-theme="{THEME[a["slug"]]}"><a href="insight/{a["slug"]}.html"><figure><img src="{UP}{a["img"]}" alt="" loading="lazy"></figure><div class="in-cb"><span class="in-cat">{a["label"]}</span><h3>{a["title"]}</h3><p>{a["stand"]}</p><em>{a["date"]} · {mins(a)}</em></div></a></li>' for a in arts)
library = f"""<section id="themes" class="in-lib" style="background: #F4F6F3">
<div class="in-wrap in-wrap--col">
<div class="in-lh"><div><div class="in-rule"></div><div class="in-eb">{L['lib_eb']}</div><h2>{L['lib_h']}</h2></div><p>{L['lib_p']}</p></div>
<div class="in-chips" role="group" aria-label="{L['lib_eb']}">{''.join(f'<button type="button" data-theme="{k}" aria-pressed="{"true" if k == "all" else "false"}" data-desc="{html.escape(L["desc"][k], quote=True)}">{v}<span>{len(arts) if k == "all" else sum(1 for a in arts if THEME[a["slug"]] == k)}</span></button>' for k, v in chips)}</div>
<p class="in-desc" aria-live="polite">{L['desc']['all']}</p>
<ul class="in-grid">{cards}</ul>
</div>
</section>"""
sub = f"""<section id="archive" class="in-sub" style="background: #001501; color: #FFFFFF">
<div class="in-wrap">
<div class="in-st"><div class="in-rule in-rule--d"></div><div class="in-eb in-eb--d">{L['sub_eb']}</div><h2>{L['sub_h']}</h2><p>{L['sub_p']}</p></div>
<form class="in-form" data-sub novalidate data-err="{html.escape(L['err'], quote=True)}" data-fail="{html.escape(L['fail'], quote=True)}">
<div class="in-fg"><label><span>{L['f_first']}</span><input name="first_name" autocomplete="given-name" required></label><label><span>{L['f_last']}</span><input name="last_name" autocomplete="family-name" required></label>
<label><span>{L['f_org']}</span><input name="company" autocomplete="organization" required></label><label><span>{L['f_mail']}</span><input name="email" type="email" autocomplete="email" required></label></div>
<div class="hp" aria-hidden="true"><input name="website" tabindex="-1" autocomplete="off"></div>
<label class="in-consent"><input type="checkbox" name="consent"><span>{L['consent']} <a href="https://www.iecoinfo.com/privacy-policy" target="_blank" rel="noopener">{L['privacy']}</a>.</span></label>
<p class="in-err" role="alert" hidden></p><button type="submit">{L['f_btn']}</button><p class="in-ok" role="status" hidden>{L['f_ok']}</p>
</form>
</div>
</section>"""
a = s.index('<section id="articles"'); b = s.index('<section id="connect"')
s = s[:a] + '\n'.join([featured, library, sub]) + '\n\n' + s[b:]
if 'insight.js' not in s:
    s = s.replace('<script src="' + UP + 'assets/contact.js" defer></script>', '<script src="' + UP + 'assets/contact.js" defer></script>\n<script src="' + UP + 'assets/insight.js" defer></script>')
open(P, 'w', encoding='utf-8').write(s)

# ---------------------------------------------------------------- article pages
bysl = {a['slug']: a for a in arts}
for a in arts:
    s = open(a['path'], encoding='utf-8').read()
    i = s.index('<section id="article"'); j = s.index('</section>', i) + len('</section>')
    art = s[i:j]
    paras = re.findall(r'<p[^>]*>(.*?)</p>', art, re.S)
    k = art.find('<div style="border-top: 1px solid #001501')
    if k < 0:  # already rebuilt: keep the previous/next block as it is
        k2 = art.find('<div class="ar-nav">')
        nav = art[k2:art.index('<div class="ar-rel">')].strip() if k2 >= 0 else ''
    else:
        nav = '<div class="ar-nav">' + art[k:art.rindex('</div>')].strip() + '</div>'
    rel = [x for x in arts if THEME[x['slug']] == THEME[a['slug']] and x['slug'] != a['slug']]
    rel += [x for x in arts if x not in rel and x['slug'] != a['slug']]
    rel = rel[:3]
    body = f"""<section id="article" class="ar" style="background: #FFFFFF">
<div class="ar-wrap">
<figure class="ar-img"><img src="{UP}../{a['img']}" alt="" loading="eager"></figure>
<div class="ar-grid">
<aside class="ar-side"><span class="in-cat">{a['label']}</span><b>{a['date']}</b><em>{mins(a)}</em><a href="../insight.html">{L['allins']}</a></aside>
<div class="ar-body"><p class="ar-stand">{paras[0]}</p>{''.join(f'<p class="ar-p{" ar-drop" if k == 0 else ""}">{p}</p>' for k, p in enumerate(paras[1:]))}</div>
</div>
{nav}
<div class="ar-rel"><h2>{L['related']}</h2><ul class="in-grid in-grid--rel">{''.join(f'<li class="in-card"><a href="{x["slug"]}.html"><figure><img src="{UP}../{x["img"]}" alt="" loading="lazy"></figure><div class="in-cb"><span class="in-cat">{x["label"]}</span><h3>{x["title"]}</h3><em>{x["date"]} · {mins(x)}</em></div></a></li>' for x in rel)}</ul></div>
</div>
</section>"""
    s = s[:i] + body + s[j:]
    open(a['path'], 'w', encoding='utf-8').write(s)
print('insight built', LANG, len(arts), 'articles')
