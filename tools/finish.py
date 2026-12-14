"""Finishing pass for every public page. Safe to run as often as you like; run it after any builder.

    python3 tools/finish.py

What it does, for each page in English and Russian:
  - a description of its own, canonical address, language alternates, favicon, theme colour and
    social-sharing tags (between the "meta" markers in <head>);
  - a "skip to content" link and a <main> landmark;
  - lazy loading and async decoding for images below the first one;
  - a label on the hidden anti-spam field;
  - no slashes in visible text ("Bond / note issuance" reads "Bond and note issuance"), with the
    original wording kept as the option value so the server lists still match;
  - "Client portal" as the header link, and the legal links pointed at this site's own pages.
It also writes robots.txt, sitemap.xml and 404.html.

SITE is the address the site will live at. Change it here if the production domain is different,
then run the script again."""
import os, re, html, glob, json, datetime

SITE = 'https://www.iecoinfo.com'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, Z = '<!-- meta -->', '<!-- /meta -->'

DESC = {
    'index.html': ("I'ECO Holdings is an independent corporate finance advisory firm in London, arranging financing for banks and financial institutions in emerging and frontier markets.",
                   "I'ECO Holdings: независимая консалтинговая компания в сфере корпоративных финансов (Лондон). Организуем финансирование для банков и финансовых институтов на развивающихся и пограничных рынках."),
    'what-we-do.html': ("What I'ECO Holdings does: financing arranged across financial institutions, mining, infrastructure, commodities, energy and real estate in emerging and frontier markets, from first call to disbursement.",
                        "Чем занимается I'ECO Holdings: организация финансирования для финансовых институтов, горнодобычи, инфраструктуры, сырьевого сектора, энергетики и недвижимости на развивающихся и пограничных рынках, от первого звонка до выдачи средств."),
    'financial-advisory.html': ("Financial advisory from I'ECO Holdings: debt and equity capital raising, strategic advisory, M&A and restructuring for institutions in emerging and frontier markets.",
                                "Финансовый консалтинг I'ECO Holdings: привлечение долгового и акционерного капитала, стратегический консалтинг, M&A и реструктуризация для институтов на развивающихся и пограничных рынках."),
    'money-management.html': ("I'ECO Capital is a global macro fund in formation: CME micro futures and a digital assets desk, risk limits set in advance, and independent custody, valuation and audit. Now seeking seed partners.",
                              "I'ECO Capital: глобальный макрофонд на этапе формирования. Микрофьючерсы CME и деск цифровых активов, лимиты риска, заданные заранее, независимые хранение активов, оценка и аудит. Ищем посевных партнёров."),
    'privacy-policy.html': ("How I'ECO Holdings collects, uses and protects personal information on this website, in its forms and in the client portal.",
                            "Как I'ECO Holdings собирает, использует и защищает персональные данные на этом сайте, в формах и в клиентском портале."),
    'terms-and-conditions.html': ("The terms on which I'ECO Holdings makes this website, its forms and its client portal available.",
                                  "Условия, на которых I'ECO Holdings предоставляет доступ к этому сайту, его формам и клиентскому порталу."),
    'insight.html': ("Insight from I'ECO Holdings: monthly commentary on the forces that shape the cost and availability of capital in emerging and frontier markets.",
                     "Аналитика I'ECO Holdings: ежемесячные комментарии о силах, которые определяют стоимость и доступность капитала на развивающихся и пограничных рынках."),
    'connect.html': ("Contact I'ECO Holdings in London: check whether we can help with your financing, send a message or book a call with the team.",
                     "Свяжитесь с I'ECO Holdings в Лондоне: проверьте, можем ли мы помочь с вашим финансированием, отправьте сообщение или запишитесь на звонок с командой."),
}
SKIP = {'en': 'Skip to content', 'ru': 'Перейти к содержанию'}
PORTAL = {'en': ('Client login', 'Client portal'), 'ru': ('Вход для клиентов', 'Клиентский портал')}
# visible wording without slashes; anything not listed falls back to "and" / "и"
SLASH = {
    'Credit union / cooperative bank': 'Credit union or cooperative bank', 'Investment bank / broker-dealer': 'Investment bank or broker-dealer',
    'Insurance / reinsurance company': 'Insurance or reinsurance company', 'Asset manager / fund': 'Asset manager or fund',
    'Lender / institution': 'Lender or institution', 'LENDER / INSTITUTION': 'LENDER OR INSTITUTION', 'Instrument / facility type': 'Instrument or facility type',
    'INSTRUMENT / FACILITY TYPE': 'INSTRUMENT OR FACILITY TYPE', 'deck / presentation': 'deck or presentation', 'Target pricing / all-in rate': 'Target pricing or all-in rate',
    'commercial bank / MFI / leasing company / other': 'commercial bank, MFI, leasing company or other', 'USD / EUR / local currency / flexible': 'USD, EUR, local currency or flexible',
    'senior loan / subordinated debt / trade finance line / guarantee facility': 'senior loan, subordinated debt, trade finance line or guarantee facility',
    'Кредитный союз / кооперативный банк': 'Кредитный союз или кооперативный банк', 'Инвестиционный банк / брокер-дилер': 'Инвестиционный банк или брокер-дилер',
    'Страховая / перестраховочная компания': 'Страховая или перестраховочная компания', 'Управляющая компания / фонд': 'Управляющая компания или фонд',
}


def unslash(s, lang):
    """Take the slashes out of what people read, leaving addresses, code and submitted values alone."""
    s = re.sub(r'<option>([^<]* / [^<]*)</option>', lambda m: f'<option value="{m.group(1)}">{m.group(1)}</option>', s)
    joiner = ' и ' if lang == 'ru' else ' and '
    def fix(t):
        if ' / ' not in t and not re.search(r'^\s*/ \d', t): return t
        for a, b in SLASH.items():
            t = t.replace(a, b)
        t = re.sub(r'(\d\d) / (\d\d)', (r'\1 из \2' if lang == 'ru' else r'\1 of \2'), t)
        t = re.sub(r'^(\s*)/ (\d\d)', (r'\1из \2' if lang == 'ru' else r'\1of \2'), t)
        return t.replace(' / ', joiner)
    parts = re.split(r'(<script[\s\S]*?</script>|<style[\s\S]*?</style>)', s)
    for i in range(0, len(parts), 2):
        seg = re.sub(r'>([^<>]+)<', lambda m: '>' + fix(m.group(1)) + '<', parts[i])
        seg = re.sub(r'((?:aria-label|placeholder|title|alt|data-desc|data-detail|data-next)=")([^"]*)(")', lambda m: m.group(1) + fix(m.group(2)) + m.group(3), seg)
        parts[i] = seg
    return ''.join(parts)


def links(s, rel, lang):
    """The header says "Client portal"; the legal links go to this site's own pages."""
    old, new = PORTAL[lang]
    s = re.sub(r'(<header[\s\S]*?</header>)', lambda m: m.group(1).replace('>' + old + '<', '>' + new + '<').replace('>Вход<', '>' + new + '<'), s)
    depth = rel.count('/') - (1 if lang == 'ru' else 0)
    up = '../' * depth
    for slug in ('privacy-policy', 'terms-and-conditions'):
        s = re.sub(r'href="https://www\.iecoinfo\.com/' + slug + r'"(?: target="_blank")?(?: rel="noopener")?', f'href="{up}{slug}.html"', s)
    # some article footers still carried placeholder links
    for word, slug in (('Конфиденциальность', 'privacy-policy'), ('Условия', 'terms-and-conditions'), ('Privacy', 'privacy-policy'), ('Terms', 'terms-and-conditions')):
        s = re.sub(r'href="#top"([^>]*)>' + word + '<', lambda m: f'href="{up}{slug}.html"{m.group(1)}>{word}<', s)
    return s


def clean_url(rel):
    """index.html → /, ru/index.html → /ru/, what-we-do.html → /what-we-do (vercel cleanUrls)."""
    u = rel[:-5] if rel.endswith('.html') else rel
    if u == 'index': return '/'
    if u.endswith('/index'): return '/' + u[:-5]
    return '/' + u


def lede(s):
    """An article's standfirst: the first long run of text after the headline."""
    i = s.find('<h1')
    for t in re.findall(r'>([^<>]{110,})<', s[i:i + 6000]):
        t = re.sub(r'\s+', ' ', html.unescape(t)).strip()
        if len(t) > 158:
            cut = t[:156]; t = cut[:cut.rfind(' ')].rstrip(',;:') + '…'
        return t
    return None


def head(s, rel, lang, en_rel):
    is_article = '/insight/' in '/' + rel
    title = html.unescape(re.search(r'<title>([^<]*)</title>', s).group(1)).strip()
    desc = DESC.get(en_rel, (None, None))[0 if lang == 'en' else 1] or (lede(s) if is_article else None)
    if desc:
        tag = f'<meta name="description" content="{html.escape(desc, quote=True)}">'
        s = re.sub(r'<meta name="description"[^>]*>', lambda m: tag, s, count=1) if '<meta name="description"' in s else s.replace('</title>', '</title>\n' + tag, 1)
    else:
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
    s = re.sub(re.escape(A) + r'[\s\S]*?' + re.escape(Z) + r'\n?', '', s)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>\n?', '', s)
    canon = SITE + clean_url(rel)
    img = re.search(r'assets/news/news-\d+\.jpg', s) if is_article else None
    og_img = SITE + '/' + (img.group(0) if img else 'assets/og.jpg')
    e = lambda x: html.escape(x, quote=True)
    block = '\n'.join([A,
        f'<link rel="canonical" href="{canon}">',
        f'<link rel="alternate" hreflang="en" href="{SITE + clean_url(en_rel)}">',
        f'<link rel="alternate" hreflang="ru" href="{SITE + clean_url("ru/" + en_rel)}">',
        f'<link rel="alternate" hreflang="x-default" href="{SITE + clean_url(en_rel)}">',
        '<link rel="icon" href="/favicon.ico" sizes="48x48">', '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">',
        '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">', '<meta name="theme-color" content="#001501">',
        f'<meta property="og:type" content="{"article" if is_article else "website"}">', '<meta property="og:site_name" content="I\'ECO Holdings">',
        f'<meta property="og:title" content="{e(title)}">', f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{canon}">', f'<meta property="og:image" content="{og_img}">',
        f'<meta property="og:locale" content="{"en_GB" if lang == "en" else "ru_RU"}">', '<meta name="twitter:card" content="summary_large_image">'])
    if en_rel == 'index.html':
        org = {'@context': 'https://schema.org', '@type': 'Organization', 'name': "I'ECO Holdings", 'url': SITE + '/', 'logo': SITE + '/assets/apple-touch-icon.png',
               'email': 'service@iecoinfo.com', 'telephone': '+44 20 8050 8008',
               'address': {'@type': 'PostalAddress', 'streetAddress': '100 Bishopsgate', 'addressLocality': 'London', 'postalCode': 'EC2N 4AG', 'addressCountry': 'GB'}}
        block += '\n<script type="application/ld+json">' + json.dumps(org, ensure_ascii=False) + '</script>'
    block += '\n' + Z
    return re.sub(r'(<meta name="description"[^>]*>)\n?', lambda m: m.group(1) + '\n' + block + '\n', s, count=1)


def body(s, lang):
    # cookie-free page statistics (Vercel Web Analytics); the script only exists once it is switched on in Vercel
    if '/_vercel/insights/script.js' not in s:
        s = s.replace('</body>', '<script defer src="/_vercel/insights/script.js"></script>\n</body>')
    if 'class="skip-link"' not in s:
        s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + f'\n<a class="skip-link" href="#main">{SKIP[lang]}</a>', s, count=1)
    # a <main> landmark between each header and its footer (the live copy, and the template copy where there is one)
    out, pos = [], 0
    for m in re.finditer(r'</header>', s):
        f = s.find('<footer', m.end())
        if f < 0: continue
        seg = s[m.end():f]
        if '<main' in seg or '</header>' in seg: continue
        out.append(s[pos:m.end()] + '\n<main id="main">' + seg.rstrip('\n') + '\n</main>\n'); pos = f
    s = ''.join(out) + s[pos:]
    # images: everything after the first one waits until it is needed
    n = [0]
    def img(m):
        t = m.group(0); n[0] += 1
        if 'loading=' not in t and n[0] > 1: t = t[:-1] + ' loading="lazy">'
        if 'decoding=' not in t: t = t[:-1] + ' decoding="async">'
        return t
    parts = re.split(r'(<template[\s\S]*?</template>)', s)
    for i, part in enumerate(parts):
        n[0] = 0
        parts[i] = re.sub(r'<img\b[^>]*>', img, part)
    s = ''.join(parts)
    s = re.sub(r'<input name="website" tabindex="-1" autocomplete="off">', '<input name="website" tabindex="-1" autocomplete="off" aria-label="Leave this field empty">', s)
    return s


def pages():
    for f in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        if rel.split('/')[0] in ('tools', 'supabase', 'portal') or rel == '404.html': continue
        yield f, rel


def not_found():
    """A plain, branded 404 with root-relative links, so it works at any depth."""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>I'ECO Holdings | Page not found</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#001501">
<link rel="stylesheet" href="/assets/site.css">
<style>
body{{margin:0;background:#001501;color:#FFFFFF;font-family:'IBM Plex Sans',system-ui,sans-serif;min-height:100vh;display:flex;flex-direction:column}}
.nf-top{{max-width:1200px;width:100%;box-sizing:border-box;margin:0 auto;padding:22px 32px}}
.nf-top a{{font-size:30px;font-weight:300;letter-spacing:1px;color:#FFFFFF;text-decoration:none}}
.nf{{flex:1;max-width:1200px;width:100%;box-sizing:border-box;margin:0 auto;padding:72px 32px 120px;display:flex;flex-direction:column;justify-content:center;gap:22px}}
.nf small{{font-size:14px;letter-spacing:3px;text-transform:uppercase;font-weight:600;color:#20CE88}}
.nf h1{{margin:0;font-family:'Cormorant Garamond',Georgia,serif;font-size:clamp(44px,6vw,76px);line-height:1.05;font-weight:500}}
.nf p{{margin:0;max-width:560px;font-size:18px;line-height:1.7;color:#C5D1C7}}
.nf nav{{display:flex;flex-wrap:wrap;gap:12px;margin-top:14px}}
.nf nav a{{display:inline-flex;align-items:center;min-height:54px;padding:0 28px;border:1px solid rgba(255,255,255,.5);color:#FFFFFF;text-decoration:none;font-size:13px;letter-spacing:2.5px;text-transform:uppercase}}
.nf nav a:first-child{{background:#FFFFFF;color:#001501;border-color:#FFFFFF}}
.nf nav a:hover{{background:#20CE88;border-color:#20CE88;color:#001501}}
</style>
</head>
<body>
<div class="nf-top"><a href="/">I'ECO</a></div>
<main class="nf" id="main">
<small>Error 404</small>
<h1>This page could not be found</h1>
<p>The address may have changed, or the page may have been moved. The links below will take you back to the main parts of the site.</p>
<p lang="ru">Страница не найдена. Возможно, адрес изменился. <a href="/ru/" style="color:#20CE88">Перейти на русскую версию</a>.</p>
<nav aria-label="Main"><a href="/">Home</a><a href="/what-we-do">What we do</a><a href="/money-management">I'ECO Capital</a><a href="/insight">Insight</a><a href="/connect">Connect</a></nav>
</main>
</body>
</html>
"""


def main():
    urls = []
    for f, rel in pages():
        lang = 'ru' if rel.startswith('ru/') else 'en'
        en_rel = rel[3:] if lang == 'ru' else rel
        s = open(f, encoding='utf-8').read()
        new = links(unslash(body(head(s, rel, lang, en_rel), lang), lang), rel, lang)
        if new != s: open(f, 'w', encoding='utf-8').write(new)
        urls.append((rel, en_rel, datetime.date.fromtimestamp(os.path.getmtime(f)).isoformat()))
    # the portal is private: it only needs the icon and the theme colour
    for f in glob.glob(os.path.join(ROOT, 'portal', '*.html')):
        s = open(f, encoding='utf-8').read()
        new = s
        if 'rel="icon"' not in new:
            new = new.replace('</title>', '</title>\n<link rel="icon" href="/favicon.ico" sizes="48x48">\n<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">\n<meta name="theme-color" content="#001501">', 1)
        new = links(unslash(new, 'en'), 'portal/x.html', 'en')
        if new != s: open(f, 'w', encoding='utf-8').write(new)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for rel, en_rel, mod in urls:
        sm.append(f'<url><loc>{SITE + clean_url(rel)}</loc><lastmod>{mod}</lastmod>'
                  f'<xhtml:link rel="alternate" hreflang="en" href="{SITE + clean_url(en_rel)}"/><xhtml:link rel="alternate" hreflang="ru" href="{SITE + clean_url("ru/" + en_rel)}"/></url>')
    sm.append('</urlset>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\nDisallow: /portal/\n\nSitemap: {SITE}/sitemap.xml\n')
    open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(not_found())
    print('finished', len(urls), 'pages; sitemap, robots and 404 written for', SITE)


if __name__ == '__main__':
    main()
