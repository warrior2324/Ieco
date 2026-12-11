"""Homepage revision 3 (11 Dec 2026): a fourth principle; the track record becomes a client-profile slider.
Edits the <template> of index.html (EN) or ru/index.html (RU); run render_static.py afterwards."""
import re, sys
PATH = sys.argv[1]; LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
s = open(PATH, encoding='utf-8').read()
t0 = s.index('<template id="page-template">'); t1 = s.index('</template>', t0)
tpl = s[t0:t1]

# ---------------- 1. a fourth principle, same format ----------------
if LANG == 'en':
    P4 = ('Partnership', 'We stay alongside our clients long after closing, building lasting relationships between institutions and the capital that serves them.',
          ['Follow-on mandates from returning clients', 'Progress shared openly in the client portal', 'Lender reporting and monitoring after disbursement'])
    old_h, new_h = 'Three principles,<br>applied to every mandate', 'Four principles,<br>applied to every mandate'
else:
    P4 = ('Партнёрство', 'Мы остаёмся рядом с клиентами и после закрытия сделки, выстраивая долгосрочные отношения между институтами и капиталом, который им служит.',
          ['Повторные мандаты от постоянных клиентов', 'Прозрачный ход работы в клиентском портале', 'Отчётность перед кредиторами и мониторинг после выдачи средств'])
    old_h, new_h = None, None
if 'data-i="3"' not in tpl[tpl.index('<ol class="pillars">'):tpl.index('</ol>', tpl.index('<ol class="pillars">'))]:
    li = (f'<li class="pl" data-i="3"><button type="button" class="pl-head" aria-expanded="false" aria-controls="pl-body-3" id="pl-btn-3">'
          f'<span class="pl-label" aria-hidden="true">{P4[0]}</span><span class="pl-word">{P4[0]}</span><span class="pl-plus" aria-hidden="true"></span></button>'
          f'<div class="pl-body" id="pl-body-3" role="region" aria-labelledby="pl-btn-3"><p class="pl-lead">{P4[1]}</p><ul class="pl-points">'
          + ''.join(f'<li>{x}</li>' for x in P4[2]) + '</ul></div><span class="pl-progress" aria-hidden="true"></span></li>')
    a = tpl.index('<ol class="pillars">'); b = tpl.index('</ol>', a)
    tpl = tpl[:b] + li + tpl[b:]
if old_h:
    tpl = tpl.replace(old_h, new_h)
else:
    tpl = re.sub(r'Три принципа,?', 'Четыре принципа,', tpl, count=1)

# ---------------- 2. track record: one client profile at a time ----------------
a = tpl.index('<ul class="dls">'); b = tpl.index('</ul>', a) + 5
ul = tpl[a:b]
deals = []
for li in re.findall(r'<li class="dl".*?</li>(?=<li|</ul>)', ul):
    g = lambda c: re.search(rf'class="{c}">(.*?)</(?:div|span|p)>', li, re.S).group(1)
    flag = re.search(r'src="(assets/flags/[a-z]+\.svg)"', li).group(1)
    geo = re.sub(r'<img[^>]*>', '', g('dl-geo'))
    role = re.findall(r'<span>(.*?)</span>', re.search(r'class="dl-role">(.*?)</div>', li, re.S).group(1))
    deals.append(dict(flag=flag, geo=geo, sector=g('dl-sector'), name=g('dl-name'), amt=g('dl-amt'), inst=g('dl-inst'), desc=g('dl-desc'), why=role[0], by=role[1]))
L = {'en': dict(prof='Client profile', inst='Mandate', why='Outcome', role='Role', prev='Previous profile', next='Next profile', of='of', pick='Choose a profile'),
     'ru': dict(prof='Профиль клиента', inst='Мандат', why='Результат', role='Роль', prev='Предыдущий профиль', next='Следующий профиль', of='из', pick='Выберите профиль')}[LANG]
n = len(deals)
slides = ''
for i, d in enumerate(deals):
    slides += (f'<article class="tp-s{" is-on" if i == 0 else ""}" role="group" aria-roledescription="slide" aria-label="{i + 1} {L["of"]} {n}: {d["name"]}"{"" if i == 0 else " aria-hidden=\"true\""}>'
               f'<div class="tp-id"><span class="tp-rings" aria-hidden="true"></span><div class="tp-flag"><img src="{d["flag"]}" alt="" width="88" height="64"></div>'
               f'<div class="tp-geo">{d["geo"]}</div><div class="tp-sector">{d["sector"]}</div><div class="tp-amt">{d["amt"]}</div><div class="tp-inst">{d["inst"]}</div></div>'
               f'<div class="tp-body"><div class="tp-k">{L["prof"]} <span>{i + 1:02d} / {n:02d}</span></div><h3 class="tp-name">{d["name"]}</h3><p class="tp-desc">{d["desc"]}</p>'
               f'<dl class="tp-facts"><div><dt>{L["inst"]}</dt><dd>{d["inst"]}</dd></div><div><dt>{L["why"]}</dt><dd>{d["why"]}</dd></div><div><dt>{L["role"]}</dt><dd>{d["by"]}</dd></div></dl></div></article>')
dots = ''.join(f'<button type="button" class="tp-dot" aria-label="{d["name"]}, {d["geo"]}"{" aria-current=\"true\"" if i == 0 else ""}><img src="{d["flag"]}" alt="" width="22" height="16"><span>{d["name"]}</span></button>' for i, d in enumerate(deals))
arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 5.5 8 12l6.5 6.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
tp = (f'<div class="tp" aria-roledescription="carousel" aria-label="{L["prof"]}"><div class="tp-stage" aria-live="polite">{slides}</div>'
      f'<div class="tp-nav"><button type="button" class="tp-arw tp-prev" aria-label="{L["prev"]}">{arrow}</button><div class="tp-dots" role="group" aria-label="{L["pick"]}">{dots}</div>'
      f'<button type="button" class="tp-arw tp-next" aria-label="{L["next"]}">{arrow}</button></div></div>')
tpl = tpl[:a] + tp + tpl[b:]
s = s[:t0] + tpl + s[t1:]
open(PATH, 'w', encoding='utf-8').write(s)
print('homepage r3', len(deals), 'profiles')
