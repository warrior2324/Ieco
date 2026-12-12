"""The I'ECO Capital page (fourth edition, 12 Dec 2026).

A fund in formation raising founding capital, which happens to have built its own platform — not a
software demo with a fund attached. A private placement memorandum made into a page: one centrepiece
graphic (the building, read three ways), words over screenshots, and the honest stage as the pitch.

Order: hero → where we are → why us → the strategy → the structure (building) → the platform we built
→ the rules → reporting → founding partners → legal. Green and white sections in turn.

The old demo builders (vx_platform, vx_portal, vx_cutaway, vx_sections desks/risk) are untouched and
kept for the future VECTOR site; this page no longer loads assets/vector.js, only assets/capital.js.

Usage: python3 tools/build_capital.py money-management.html [en|ru]"""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import vx_common
from vx_common import T, A, eb, h2

PATH = sys.argv[1]
LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
vx_common.set_lang(LANG)
import vx_building
from vx_sections import seed_form


# ---------------------------------------------------------------- 1 · hero
def hero(orbit):
    return f"""<section id="top" class="hero" style="background: #001501; color: #FFFFFF; position: relative; overflow: hidden">
<div class="hero-art" style="position: absolute; right: -160px; top: -220px">{orbit}</div>
<div style="position: relative; max-width: 1200px; margin: 0 auto; padding: 200px 32px 112px; display: flex; flex-direction: column; gap: 24px">
<div class="vx-eb" style="color: #20CE88"><span style="background: #20CE88"></span>{T('Money management')}</div>
<h1 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: clamp(54px, 7vw, 92px); line-height: 1.02; font-weight: 500; letter-spacing: -0.01em">{T('I’ECO Capital')}</h1>
<p class="cp-kick">{T('A global macro fund, in formation.')}</p>
<p style="margin: 0; max-width: 720px; font-size: 20px; line-height: 1.65; color: #DCE5DD">{T('Built on a decade of advisory work in emerging markets, I’ECO Capital will trade the world’s most liquid futures markets, with discipline as the edge and every decision on the record from day one.')}</p>
<div class="cp-status"><i></i>{T('Open to founding partners · London')}</div>
<div style="display: flex; gap: 14px; flex-wrap: wrap; margin-top: 6px">
<a class="vx-btn vx-btn--light" href="#seed-form">{T('Request the founding brief')}</a>
<a class="vx-btn vx-btn--line" href="#structure">{T('How the fund will work')}</a>
</div>
</div>
</section>"""


# ---------------------------------------------------------------- 2 · where we are
def journey():
    STEPS = [
        ('done', 'The platform', 'Research, risk control and record-keeping, built in-house.'),
        ('next', 'Our own capital', 'The firm’s own capital goes in before anyone else’s, building the record.'),
        ('here', 'Founding partners', 'A small group backs the manager at founding terms. This is where we are.'),
        ('', 'Fund launch', 'The fund launches on an established, regulated platform, independently administered.'),
        ('', 'A track record', 'An audited record opens the fund to institutional capital.'),
    ]
    tick = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 6.2 5 8.6 9.6 3.6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
    items = ''.join(
        f'<li class="jn-s{" jn-s--" + st if st else ""}" style="--i: {i}"><span class="jn-dot">{tick if st == "done" else ""}</span>'
        f'{f"<em class=\"jn-here\">{T('We are here')}</em>" if st == "here" else ""}'
        f'<b>{T(t)}</b><p>{T(d)}</p></li>'
        for i, (st, t, d) in enumerate(STEPS))
    return f"""<section id="journey" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Where we are')}{h2('A fund built in the right order')}
<p class="vx-p">{T('We put our own capital in first, and nothing on this page is an offer to invest in a running fund. It is an invitation to help build one, on founding terms, before the track record exists.')}</p></div>
<ol class="jn" data-jn>{items}</ol>
</div>
</section>"""


# ---------------------------------------------------------------- 3 · why us
def thesis():
    COLS = [
        ('We see these markets daily', 'I’ECO’s advisory business finances banks and institutions across emerging markets. That work gives the fund a standing view of currencies, rates, commodities and policy, earned client by client rather than bought from a terminal.'),
        ('Discipline beats prediction', 'We do not claim to know what markets will do next. We claim something more durable: positions sized by rule, risk decided before the trade, and the humility to let the rules overrule conviction.'),
        ('Everything on the record', 'Every decision is journalled with its reasoning and reconciled daily, from the first trade of our own capital. When we show partners a track record, it can be verified, not just believed.'),
    ]
    cols = ''.join(f'<li style="--i: {i}"><span class="cp-num">0{i + 1}</span><h3>{T(t)}</h3><p>{T(d)}</p></li>' for i, (t, d) in enumerate(COLS))
    return f"""<section id="thesis" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Why us', True)}{h2('The case for this fund', True)}</div>
<ul class="cp-cols vx-reveal">{cols}</ul>
</div>
</section>"""


# ---------------------------------------------------------------- 4 · the strategy
def strategy():
    chips = ''.join(f'<li>{T(x)}</li>' for x in ['Equity indices', 'Rates', 'Currencies', 'Energy', 'Metals'])
    return f"""<section id="strategy" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in cp-strat">
<div class="vx-head vx-reveal" style="margin: 0">{eb('The strategy')}{h2('Global macro, in the most liquid markets')}</div>
<div class="cp-strat-b vx-reveal">
<p>{T('The fund will express macro views on growth, inflation, policy and flows through exchange-traded futures on the deepest markets in the world, with central clearing and daily liquidity. No private positions, no lock-ups on the portfolio, nothing that cannot be exited cleanly.')}</p>
<ul class="cp-chips" aria-label="{A('Markets')}">{chips}</ul>
<p>{T('Alongside the core book, a small research allocation studies digital assets and event markets. It is separately capitalised, runs under the same rules, and scales only if it proves itself.')}</p>
</div>
</div>
</section>"""


# ---------------------------------------------------------------- 6 · the platform we built
def platform_peek():
    up = '../' if PATH.startswith('ru/') else ''
    return f"""<section id="vector" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in cp-peek">
<div class="cp-peek-t vx-reveal">
{eb('The platform we built')}{h2('VECTOR')}
<p>{T('Rather than renting a stack of third-party tools, we built our own: one environment where research, risk control and the decision record live together, protected by post-quantum encryption. It is how the rules in the next section are enforced rather than merely promised.')}</p>
<p>{T('VECTOR is proprietary, and what it watches and how it decides stay inside the firm. We demonstrate it to qualified partners in person, not on a website.')}</p>
<a class="cp-peek-cta" href="connect.html?for=seed#book">{T('Book a demonstration')}</a>
</div>
<figure class="cp-glimpse vx-reveal">
<div class="cp-glimpse-f"><img src="{up}assets/media/vector-glimpse.jpg" alt="{A('A deliberately blurred view of the VECTOR platform')}" loading="lazy"></div>
<figcaption>{T('VECTOR · shown to qualified partners on request.')}</figcaption>
</figure>
</div>
</section>"""


# ---------------------------------------------------------------- 7 · the rules
def rules():
    RULES = [
        ('Every position is sized to its volatility', 'So no single market can sink the book.'),
        ('The exit is set before the entry', 'A stop and a target exist before any order does. We never negotiate with a losing position.'),
        ('Correlated ideas share one cap', 'So five trades cannot secretly be one trade.'),
        ('A daily loss limit cuts risk automatically', 'Bad days are kept small enough for the week to absorb.'),
        ('The person who trades cannot move cash', 'Custody, valuation and audit sit outside the firm. Discipline does not depend on trust.'),
    ]
    cards = ''.join(
        f'<li class="rl" style="--i: {i}"><button type="button" class="rl-c" aria-expanded="false"><span class="rl-in">'
        f'<span class="rl-f"><em>{T("Rule")} 0{i + 1}</em><b>{T(t)}</b><i class="rl-hint" aria-hidden="true">{T("Why")}</i></span>'
        f'<span class="rl-b"><em>{T("So that")}</em><p>{T(d)}</p></span></span></button></li>'
        for i, (t, d) in enumerate(RULES))
    return f"""<section id="rules" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('The rules', True)}{h2('Risk, decided in advance', True)}
<p class="vx-p vx-p--dark">{T('Five rules, enforced by the platform on every order. Each one exists to prevent something specific. Turn them over.')}</p></div>
<ul class="rl-grid">{cards}</ul>
</div>
</section>"""


# ---------------------------------------------------------------- 8 · reporting
def reporting():
    CARDS = [
        ('Monthly', 'A capital account statement and the fund’s value, prepared by the independent administrator.'),
        ('Quarterly', 'A letter from the manager: what we did, why, and what we see ahead.'),
        ('Annually', 'Financial statements audited by an independent firm.'),
    ]
    cards = ''.join(f'<li style="--i: {i}"><b>{T(t)}</b><p>{T(d)}</p></li>' for i, (t, d) in enumerate(CARDS))
    return f"""<section id="reporting" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Reporting')}{h2('What partners will receive')}
<p class="vx-p">{T('Partners receive independent reporting on a schedule, not a trading screen. Numbers reach you from the administrator and the auditor, not from us, and the client portal keeps every document in one place.')}</p></div>
<ul class="cp-rep vx-reveal">{cards}</ul>
</div>
</section>"""


# ---------------------------------------------------------------- 9 · founding partners
def founding():
    steps = ''.join(f'<li style="--i: {i}"><span>{i + 1}</span><b>{T(t)}</b><em>{T(d)}</em></li>' for i, (t, d) in enumerate([
        ('Register', 'Tell us who you are, in two minutes.'),
        ('A call with the founders', 'We walk through the fund, the platform and the plan.'),
        ('Documents under NDA', 'Founding terms, structure and the full brief, in writing.'),
    ]))
    return f"""<section id="seed" class="vx-sec vx-sec--found" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Founding partners', True)}{h2('Back the fund before the track record exists', True)}
<p class="vx-p vx-p--dark">{T('We are looking for a small number of partners who understand what is being built, bring patience and relevant networks, and value evidence over promises. In return: founding terms set out in the documents, priority capacity as the fund grows, and direct access to the team.')}</p></div>
<ol class="cp-steps vx-reveal">{steps}</ol>
<div class="sp">
<div class="sp-doc vx-reveal">
<div class="sp-top"><span class="sp-mark">I’ECO CAPITAL</span><span>{T('Founding brief · abridged')}</span><span class="sp-conf">{T('Confidential · professional investors only')}</span></div>
<blockquote class="sp-q">{T('Markets reward discipline more than prediction.')}</blockquote>
<p class="sp-lead">{T('The fund starts with the firm’s own capital, a platform built in-house and rules decided in advance. Founding partners join at the only moment founding economics are available: before the track record, with full sight of how it is being built.')}</p>
<div class="sp-body">
<div class="sp-s"><span class="sp-n">01</span><div><h4>{T('The fund')}</h4><p>{T('Global macro futures at the core, a separately capitalised digital research book alongside, on a regulated platform with independent administration, audit and custody.')}</p></div></div>
<div class="sp-s"><span class="sp-n">02</span><div><h4>{T('The platform')}</h4><p>{T('VECTOR, our own environment for research, risk and records, demonstrated in person.')}</p></div></div>
<div class="sp-s"><span class="sp-n">03</span><div><h4>{T('The terms')}</h4><p>{T('Founding economics in recognition of early commitment, set out in the offering documents and shared under NDA.')}</p></div></div>
</div>
<div class="sp-sign"><div><b>{T('I’ECO Holdings')}</b><span>{T('100 Bishopsgate, London')}</span></div>
<div class="sp-cta"><a class="vx-btn--dark" href="#seed-form">{T('Register interest')}</a><a class="vx-btn--outline" href="connect.html?for=seed#book">{T('Book a call')}</a></div></div>
</div>
<div class="sp-side" id="seed-form"><div class="sp-sh"><h3>{T('Register interest')}</h3><p>{T('For professional investors only. Every registration is read by the founding team.')}</p></div>{seed_form()}</div>
</div>
<p class="seed-legal seed-legal--dark">{T('This section is directed only at investment professionals and certified high-net-worth or sophisticated investors. I’ECO Capital is in formation and does not currently manage third-party capital. Nothing on this page is an offer or solicitation to invest, and any investment will be made solely on the basis of the offering documents.')}</p>
</div>
</section>"""


# ---------------------------------------------------------------- assemble
s = open(PATH, encoding='utf-8').read()
src = open(os.path.join(os.path.dirname(PATH) or '.', 'what-we-do.html'), encoding='utf-8').read()
i = src.index('<svg class="orbit"')
ORBIT = src[i:src.index('</svg>', i) + 6]

body = '\n\n'.join([hero(ORBIT), journey(), thesis(), strategy(), vx_building.build(), platform_peek(), rules(), reporting(), founding()])
a = s.index('<section id="top"')
END = '<!-- /vector -->'
b = (s.index(END) + len(END)) if END in s else s.index('</main>')
s = s[:a] + body + '\n' + END + s[b:]
s = re.sub(r'<title>[^<]*</title>', '<title>' + T("I'ECO Holdings | I'ECO Capital") + '</title>', s, count=1)
# this page loads the lighter script, not the demo engine
s = s.replace('assets/vector.js', 'assets/capital.js')
open(PATH, 'w', encoding='utf-8').write(s)
print('I\'ECO Capital page built', LANG)
if LANG == 'ru' and vx_common.MISSING:
    json.dump(vx_common.MISSING, open('/tmp/vx_missing.json', 'w'), ensure_ascii=False, indent=0)
    print('missing translations:', len(vx_common.MISSING), '→ /tmp/vx_missing.json')
