"""The I'ECO Capital page (fifth edition, 12 Dec 2026).

A fund in formation, set out the way a careful investor would want to read it: what is being built,
how it is organised, why it deserves backing, what partners receive, and how to
take part. One centrepiece drawing (the building, an exploded axonometric), words over screenshots,
and the honest stage stated up front.

Order: hero → what we are building (with where we are) → the structure → why I'ECO Capital (five
pillars: the fund's two desks, platform, research, risk, team) → reporting → client portal → seed partners → legal.
Green and white sections in turn.

The old demo builders (vx_platform, vx_portal, vx_cutaway, vx_building, vx_sections desks/risk) are
untouched and kept for the future VECTOR site; this page loads only assets/capital.js.

Usage: python3 tools/build_capital.py money-management.html [en|ru]"""
import os, re, sys, json, math
sys.path.insert(0, os.path.dirname(__file__))
import vx_common
from vx_common import T, A, eb, h2

PATH = sys.argv[1]
LANG = sys.argv[2] if len(sys.argv) > 2 else 'en'
vx_common.set_lang(LANG)
import vx_axo
import vx_cap2
from vx_sections import seed_form

UP = '../' if PATH.startswith('ru/') else ''
TICK = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 6.2 5 8.6 9.6 3.6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'


def ico(d, vb=32):
    return f'<svg class="ic" viewBox="0 0 {vb} {vb}" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">{d}</g></svg>'


IC = {
    'globe': '<circle cx="16" cy="16" r="11"/><ellipse cx="16" cy="16" rx="4.6" ry="11"/><path d="M5 16h22M7 10h18M7 22h18"/>',
    'aim': '<circle cx="15" cy="17" r="10"/><circle cx="15" cy="17" r="5"/><path d="M15 17 26 6M21.5 6H26v4.5"/>',
    'layers': '<path d="M16 5 28 11 16 17 4 11Z"/><path d="M4 16l12 6 12-6M4 21l12 6 12-6"/>',
    'chip': '<rect x="9" y="9" width="14" height="14" rx="2"/><path d="M13 5v4M19 5v4M13 23v4M19 23v4M5 13h4M5 19h4M23 13h4M23 19h4M13.5 14l2.5 4 2.5-4"/>',
    'coins': '<ellipse cx="16" cy="10" rx="9" ry="3.6"/><path d="M7 10v6c0 2 4 3.6 9 3.6s9-1.6 9-3.6v-6M7 16v6c0 2 4 3.6 9 3.6s9-1.6 9-3.6v-6"/>',
    'people': '<circle cx="11" cy="12" r="4"/><circle cx="22" cy="13" r="3.2"/><path d="M4 26c0-4.4 3.1-7.5 7-7.5s7 3.1 7 7.5M19.5 19.2c.8-.3 1.6-.5 2.5-.5 3.3 0 6 2.7 6 6.3"/>',
    'shield': '<path d="M16 4 26 8v7c0 6.2-4.2 10.6-10 13C10.200 25.600 6 21.200 6 15V8Z"/><path d="m11.500 15.500 3.200 3.200 5.800-6.200"/>',
    'flag': '<path d="M8 28V5M8 6h15l-3.500 5 3.500 5H8"/>',
    'record': '<path d="M9 4h10l5 5v19H9Z"/><path d="M19 4v5h5M12.500 19.500l2.600 2.600 4.800-5.200M12.500 13h5"/>',
    'chat': '<path d="M5 7h22v14H14l-6 5v-5H5Z"/><path d="M10 12h12M10 16h8"/>',
    'first': '<path d="M16 4l3.600 7.400 8.100 1.100-5.900 5.700 1.400 8.100L16 22.500 8.800 26.300l1.400-8.100L4.300 12.500l8.100-1.100Z"/>',
    'docs': '<path d="M8 4h11l5 5v19H8Z"/><path d="M19 4v5h5M12 15h8M12 19h8M12 23h5"/>',
    'track': '<path d="M5 16h22"/><circle cx="8" cy="16" r="3"/><circle cx="16" cy="16" r="3"/><circle cx="24" cy="16" r="3"/><path d="m6.600 16 1 1 1.800-2"/>',
    'clock': '<circle cx="16" cy="16" r="11"/><path d="M16 9v7l4.500 3"/>',
    'lock': '<rect x="7" y="14" width="18" height="13" rx="2"/><path d="M11 14v-4a5 5 0 0 1 10 0v4M16 19v3"/>',
    'cal': '<rect x="5" y="7" width="22" height="20" rx="2"/><path d="M5 13h22M11 4v6M21 4v6M10 18h3M15 18h3M20 18h2M10 22h3M15 22h3"/>',
}


# ---------------------------------------------------------------- 1 · hero
def hero(orbit):
    return f"""<section id="top" class="hero" style="background: #001501; color: #FFFFFF; position: relative; overflow: hidden">
<div class="hero-art hero-art--cap" style="position: absolute; right: -160px; top: -220px">{orbit}</div>
<div style="position: relative; max-width: 1200px; margin: 0 auto; padding: 200px 32px 112px; display: flex; flex-direction: column; gap: 24px">
<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88">{T('Money management')}</div>
<h1 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 84px; line-height: 1.02; font-weight: 400; letter-spacing: -0.01em">{T('I\'ECO Capital')}</h1>
<p class="cp-kick">{T('A global macro fund, in formation.')}</p>
<p style="margin: 0; max-width: 720px; font-size: 20px; line-height: 1.65; color: #DCE5DD">{T('Built on I\'ECO’s advisory work in emerging markets, I\'ECO Capital will trade CME micro futures across two desks: traditional markets and digital assets. Discipline is the edge, and every decision is on the record from day one.')}</p>
<div class="cp-hrow"><div class="cp-status"><i></i>{T('Seeking seed partners worldwide')}</div>
<a class="vx-btn vx-btn--light" href="#seed-form">{T('Request the seed brief')}</a>
<a class="vx-btn vx-btn--line" href="#structure">{T('How it is built')}</a></div>
</div>
</section>"""


# ---------------------------------------------------------------- 2 · what we are building, and where we are
def overview():
    COLS = [
        ('globe', 'What we do', 'We are building a global macro fund with two desks. The futures desk will trade CME micro futures on equity indices, interest rates, currencies, energy and metals. The digital assets desk will trade Bitcoin, Ether and Solana through CME micro futures, under the same limits.'),
        ('aim', 'What we aim for', 'To grow partners’ capital steadily, with risk decided in advance, and to earn institutional trust the only way it can be earned: with a record that is independently valued, audited and open to inspection.'),
        ('layers', 'How we are set out', 'Two desks, run on one platform we built ourselves, with a research desk, a risk function that answers to the board, and a board above them all. Custody, valuation and audit sit outside the firm.'),
    ]
    cols = ''.join(f'<li style="--i: {i}">{ico(IC[k])}<h3>{T(t)}</h3><p>{T(d)}</p></li>' for i, (k, t, d) in enumerate(COLS))
    FACTS = [('Strategy', 'Global macro'), ('Instruments', 'CME micro futures'), ('Desks', 'Futures and digital assets'),
             ('Liquidity', 'Daily, centrally cleared'), ('Platform', 'VECTOR, built in-house'), ('Status', 'In formation')]
    facts = ''.join(f'<div><dt>{T(a)}</dt><dd>{T(b)}</dd></div>' for a, b in FACTS)
    STEPS = [
        ('done', 'chip', 'The platform', 'VECTOR is built: research, risk control and record-keeping in one environment.', 'Complete'),
        ('talk', 'people', 'Seed partners', 'A small group of partners backs the fund on founding terms. Their capital starts the record.', 'In conversation'),
        ('', 'shield', 'Regulated set-up', 'The fund is established on a regulated platform; administrator, auditor and custodian are appointed.', 'Planned'),
        ('', 'flag', 'Fund launch', 'The fund opens to its first investors.', 'Planned'),
        ('', 'record', 'Audited record', 'An audited track record opens the fund to institutional capital.', 'The goal'),
    ]
    items = ''.join(
        f'<li class="wh-s{" wh-s--" + st if st else ""}{" wh-s--pin" if i == 1 else ""}" style="--i: {i}"{f" data-here=\"{A('We are here')}\"" if i == 1 else ""}><span class="wh-ic">{ico(IC[k])}</span>'
        f'<span class="wh-tag">{TICK if st == "done" else ""}{T(tag)}</span><b>{T(t)}</b><p>{T(d)}</p></li>'
        for i, (st, k, t, d, tag) in enumerate(STEPS))
    return f"""<section id="overview" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('What we are building')}{h2('Two desks, one platform, one set of limits')}
<p class="vx-p">{T('I\'ECO Capital is the investment arm of I\'ECO Holdings, now in formation. This page sets out plainly what we are building, how it is organised and how far along we are.')}</p></div>
<ul class="ov-cols" data-rv>{cols}</ul>
<dl class="ov-facts vx-reveal" aria-label="{A('At a glance')}">{facts}</dl>
<div class="wh" id="journey">
<div class="wh-head vx-reveal"><h3>{T('Where we are')}</h3>
<p>{T('The platform is built, and we are now in conversation with seed partners, whose capital will start the fund’s record. Nothing on this page is an offer to invest in a running fund.')}</p></div>
<div class="wh-track" data-rv style="--n: {len(STEPS)}">
<div class="wh-rail"><i></i><span class="wh-pin"><em>{T('We are here')}</em></span></div>
<ol class="wh-steps">{items}</ol>
</div>
<p class="wh-note">{T('Indicative sequence. Timing depends on regulatory and third-party approvals.')}</p>
</div>
</div>
</section>"""


# ---------------------------------------------------------------- 4 · why I'ECO Capital: five pillars
def v_team():
    """One team, five kinds of experience around it."""
    cx, cy, r = 210, 172, 112
    names = ['Quantitative trading', 'Economics', 'Finance', 'Traditional markets', 'Non-traditional markets']
    nodes = ''
    for i, n in enumerate(names):
        a = math.radians(-90 + i * 72)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        lx, ly = cx + (r + 20) * math.cos(a), cy + (r + 20) * math.sin(a)
        anc = 'middle' if abs(math.cos(a)) < 0.3 else ('start' if math.cos(a) > 0 else 'end')
        words = T(n).split(' ')
        lines = [T(n)] if len(words) == 1 or anc == 'middle' else [' '.join(words[:-1]), words[-1]]
        ty = ly + (4 if anc != 'middle' else (-2 if math.sin(a) < 0 else 12)) - (len(lines) - 1) * 8
        txt = ''.join(f'<tspan x="{lx:.1f}" dy="{0 if j == 0 else 16}">{ln}</tspan>' for j, ln in enumerate(lines))
        nodes += (f'<g class="wv-node" style="--k: {i}"><path d="M{cx} {cy}L{x:.1f} {y:.1f}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="6"/>'
                  f'<text x="{lx:.1f}" y="{ty:.1f}" text-anchor="{anc}">{txt}</text></g>')
    return (f'<svg class="wv wv-fund" viewBox="-40 0 500 344" role="img" aria-label="{A("One team that combines five kinds of experience")}">'
            f'<circle class="wv-ring" cx="{cx}" cy="{cy}" r="{r}"/><circle class="wv-ring wv-ring--in" cx="{cx}" cy="{cy}" r="72"/>{nodes}'
            f'<circle class="wv-core" cx="{cx}" cy="{cy}" r="48"/><text class="wv-ct" x="{cx}" y="{cy - 3}" text-anchor="middle">{T("One")}</text><text class="wv-ct" x="{cx}" y="{cy + 17}" text-anchor="middle">{T("team")}</text></svg>')


def v_risk():
    """Four limits, each drawn as what it does: sizing, exits, linked ideas, the daily stop."""
    def panel(x, y, title, inner):
        return f'<g transform="translate({x} {y})"><rect class="rk-p" width="212" height="182" rx="4"/><text class="rk-t" x="14" y="25">{T(title)}</text>{inner}</g>'
    def wave(x0, amp, seed):
        pts = [(x0 + i * 4, 68 + amp * math.sin(i * 0.9 + seed) * (1 if i % 3 else 0.55) + amp * 0.45 * math.sin(i * 2.3 + seed)) for i in range(20)]
        return 'M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts)
    a = (f'<path class="rk-l" d="{wave(18, 3.2, 0.4)}"/><path class="rk-l rk-l--w" d="{wave(118, 12, 1.1)}"/>'
         f'<rect class="rk-b" x="33" y="94" width="46" height="46"/><rect class="rk-b" x="145" y="118" width="22" height="22"/>'
         f'<text class="rk-s" x="56" y="158" text-anchor="middle">{T("Calm market")}</text><text class="rk-s" x="156" y="158" text-anchor="middle">{T("Volatile market")}</text>'
         f'<text class="rk-k" x="106" y="174" text-anchor="middle">{T("Same risk either way")}</text>')
    price = 'M14 122 L34 116 L50 124 L70 104 L88 110 L106 92 L124 98 L142 78 L160 84 L178 64'
    b = (f'<path class="rk-d rk-d--g" d="M14 62H198"/><path class="rk-d" d="M14 112H198"/><path class="rk-d rk-d--a" d="M14 142H198"/>'
         f'<text class="rk-s rk-s--g" x="198" y="56" text-anchor="end">{T("Target")}</text><text class="rk-s" x="198" y="106" text-anchor="end">{T("Entry")}</text><text class="rk-s rk-s--a" x="198" y="158" text-anchor="end">{T("Stop")}</text>'
         f'<path class="rk-price" d="{price}" pathLength="1"/><circle class="rk-e" cx="50" cy="112" r="4.5"/>'
         f'<text class="rk-k" x="14" y="174">{T("Both set before the order")}</text>')
    c = (f'<circle class="rk-ring" cx="78" cy="96" r="50"/><circle class="rk-c" cx="62" cy="86" r="19"/><circle class="rk-c" cx="92" cy="84" r="19"/><circle class="rk-c" cx="78" cy="110" r="19"/>'
         f'<circle class="rk-c rk-c--o" cx="168" cy="96" r="19"/><text class="rk-s" x="78" y="164" text-anchor="middle">{T("One limit")}</text><text class="rk-s" x="168" y="164" text-anchor="middle">{T("Its own")}</text>')
    d = (f'<rect class="rk-m" x="14" y="72" width="184" height="14" rx="7"/><rect class="rk-f" x="14" y="72" width="129" height="14" rx="7"/>'
         f'<path class="rk-lim" d="M143 60V98"/><text class="rk-s rk-s--a" x="143" y="52" text-anchor="middle">{T("Limit")}</text>'
         f'<g class="rk-lock" transform="translate(97 108)"><rect x="0" y="9" width="18" height="14" rx="2"/><path d="M4 9V6a5 5 0 0 1 10 0v3"/></g>'
         f'<text class="rk-s" x="106" y="150" text-anchor="middle">{T("Risk is cut automatically")}</text><text class="rk-k" x="106" y="168" text-anchor="middle">{T("New trades wait for the next session")}</text>')
    return (f'<svg class="wv rk" viewBox="0 0 440 396" role="img" aria-label="{A("Four risk limits: position size set by volatility, exits set before entry, one limit for linked ideas and a daily loss limit")}">'
            + panel(0, 0, 'Sized to volatility', a) + panel(228, 0, 'Exit before entry', b)
            + panel(0, 198, 'Linked ideas, one limit', c) + panel(228, 198, 'Daily loss limit', d)
            + f'<text class="wv-cap" x="220" y="392" text-anchor="middle">{T("Set by the board, enforced by the platform on every order")}</text></svg>')


def why():
    chips = ''.join(f'<li>{T(x)}</li>' for x in ['Equity indices', 'Interest rates', 'Currencies', 'Energy', 'Metals'])
    reads = ''.join(f'<li>{T(x)}</li>' for x in ['Overnight brief', 'Ranked news wire', 'Economic calendar', 'Market positioning'])
    P = [
        ('The fund', 'In formation', 'Two desks, one set of limits',
         [T('I\'ECO Capital runs two desks, and both will trade exchange-listed, centrally cleared futures on CME Group markets. Every position has a transparent price, a daily settlement and a clearing house behind it.'),
          T('The futures desk covers traditional markets. The digital assets desk covers Bitcoin, Ether and Solana. Each desk is capitalised and reported separately, so each is judged on its own record.')],
         vx_cap2.buildings(), ''),
        ('The platform', 'Built in-house', 'VECTOR, our own platform',
         [T('Rather than renting a stack of third-party tools, we built our own: one environment where research, risk control and the decision record live together, protected by post-quantum encryption. It is how the limits are enforced rather than merely promised.'),
          T('VECTOR is proprietary, and what it watches and how it decides stay inside the firm. We demonstrate it to qualified partners in person, not on a website.')],
         f'<figure class="cp-glimpse wy-glimpse"><div class="cp-glimpse-f"><img src="{UP}assets/media/vector-glimpse.jpg" alt="{A("A deliberately blurred view of the VECTOR platform")}" width="1800" height="1104" loading="lazy" decoding="async"></div><figcaption>{T("VECTOR · shown to qualified partners on request.")}</figcaption></figure>',
         f'<a class="cp-peek-cta" href="connect.html?for=seed#book">{T("Book a demonstration")}</a>'),
        ('The intelligence desk', 'Research', 'A research desk with a view from the ground',
         [T('The desk will bring prices, policy, news and positioning together with what I\'ECO’s advisory business sees first-hand in emerging markets: how banks are funding themselves, where capital is moving and what regulators are doing.'),
          T('Its job is to form views and to challenge them. It does not place trades, and no view reaches the portfolio without passing the risk limits.')],
         f'<figure class="cp-glimpse wy-glimpse"><div class="cp-glimpse-f"><img src="{UP}assets/media/intel-glimpse.jpg" alt="{A("A deliberately blurred view of the intelligence desk inside VECTOR")}" width="1364" height="1104" loading="lazy" decoding="async"></div><figcaption>{T("The intelligence desk inside VECTOR · deliberately blurred.")}</figcaption></figure>',
         f'<ul class="cp-chips" aria-label="{A("What the desk reads")}">{reads}</ul>'),
        ('Risk management', 'Enforced by the platform', 'Risk decided before the trade',
         [T('Four limits apply to every order, and the platform will not send an order that breaks one. Each position is sized to the market’s volatility, its exit is fixed before it is opened, linked ideas share a single limit, and a daily loss limit cuts risk automatically.'),
          T('The limits are set by the board, and only a recorded board decision can change one. Risk answers to the board, not to the trading desks, and custody, valuation and audit will sit outside the firm.')],
         v_risk(), ''),
        ('The team', 'In place', 'Quantitative, economic and market experience',
         [T('The team brings together quantitative traders, economics and finance graduates, and specialists from both traditional and non-traditional markets. The mix is deliberate: models are challenged by people who understand the economy, and economic views are tested by people who can measure them.'),
          T('Between them, the team covers the full path of a trade: economic research, model building, execution in futures and digital asset markets, risk measurement and the engineering behind VECTOR. The core skills sit inside the firm, not with outside vendors.'),
          T('The same team built VECTOR and works alongside I\'ECO Holdings, whose advisory business has executed 172 projects and arranges financing for financial institutions in emerging and frontier markets. That gives the desks a view of capital flows that most trading teams never see.')],
         vx_cap2.team_tree(), ''),
    ]
    tabs = ''.join(f'<button type="button" role="tab" id="wy-t{i}" aria-controls="wy-p{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">'
                   f'<span class="wy-n">0{i + 1}</span><span class="wy-l"><b>{T(n)}</b><em>{T(st)}</em></span><i></i></button>' for i, (n, st, *_) in enumerate(P))
    panes = ''.join(
        f'<div class="wy-pane{" wy-pane--stack" if i in (0, 4) else ""}{" on" if i == 0 else ""}" role="tabpanel" id="wy-p{i}" aria-labelledby="wy-t{i}"{"" if i == 0 else " hidden"}>'
        f'<div class="wy-text"><span class="wy-st">{T(st)}</span><h3>{T(t)}</h3>{"".join(f"<p>{x}</p>" for x in ps)}{cta}</div>'
        f'<div class="wy-vis">{vis}</div></div>'
        for i, (n, st, t, ps, vis, cta) in enumerate(P))
    return f"""<section id="why" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Why I\'ECO Capital')}{h2('What stands behind the fund')}
<p class="vx-p">{T('Five things, each of which can be inspected: the fund and its two desks, the platform it runs on, the research that informs it, the risk discipline that constrains it and the people responsible for it.')}</p></div>
<div class="wy vx-reveal" data-wy>
<div class="wy-tabs" role="tablist" aria-label="{A('Why I\'ECO Capital')}">{tabs}</div>
<div class="wy-panes">{panes}</div>
</div>
</div>
</section>"""


# ---------------------------------------------------------------- 6 · reporting: a year at a glance
def reporting():
    months = [T(x) for x in ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')]
    tracks = [('Monthly', 'Capital account statement and NAV, from the independent administrator', 'm', list(range(12))),
              ('Quarterly', 'Investor letter with performance attribution, risk review and market outlook', 'q', [0, 3, 6, 9]),
              ('Annually', 'Audited financial statements for the prior year', 'a', [3])]
    grid = ''.join(f'<div class="ry-row"><div class="ry-l"><i class="ry-{c}"></i><b>{T(a)}</b><span>{T(b)}</span></div><div class="ry-cells">{"".join(f"<span class=\"{"on" if k in ks else ""}\" style=\"--k: {k}\"></span>" for k in range(12))}</div></div>' for a, b, c, ks in tracks)
    B = [('flag', 'Founding terms', 'Preferential economics in recognition of an early commitment. The terms are agreed privately with each partner and set out in the offering documents.'),
         ('layers', 'Priority capacity', 'First call on capacity as the fund grows, before it opens to a wider group of investors.'),
         ('people', 'Direct access to the team', 'A direct line to the people responsible for the portfolio, the platform and risk, not to a sales desk.'),
         ('lock', 'The client portal', 'A private portal for your statements, documents, messages and timeline, open at any hour.'),
         ('chip', 'The tools we are building', 'Early sight of what we build next, including VECTOR and the intelligence desk, demonstrated to partners in person.'),
         ('globe', 'I\'ECO transactions', 'Sight of transactions that I\'ECO Holdings advises on in emerging and frontier markets, where the mandate allows.')]
    cards = ''.join(f'<li style="--i: {i}">{ico(IC[k])}<b>{T(t)}</b><p>{T(d)}</p></li>' for i, (k, t, d) in enumerate(B))
    return f"""<section id="reporting" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Seed partnership', True)}{h2('What seed partners receive', True)}
<p class="vx-p vx-p--dark">{T('Seed partners are more than investors in a fund. They join at the beginning, on founding terms, with access and involvement that later investors will not have. Independent reporting is one part of it.')}</p></div>
<ul class="sb" data-rv>{cards}</ul>
<div class="ry ry--cap ry--slim" data-rv><div class="ry-head"><h3>{T('Independent reporting')}</h3><p>{T('On a fixed schedule, from the administrator and the auditor, not from us. Every statement and letter is also kept in your portal.')}</p></div>
<div class="ry-scroll"><div class="ry-grid"><div class="ry-row ry-row--m"><div class="ry-l"></div><div class="ry-cells">{''.join(f'<span>{m}</span>' for m in months)}</div></div>{grid}
</div></div>
<p class="ry-note">{T('Statements and letters are issued after each period closes; audited accounts follow the financial year end.')}</p></div>
<p class="sb-conf">{ico(IC['lock'])}<span>{T('Seed partnership carries further benefits beyond those listed here. They are discussed in confidence between I\'ECO and each partner, and recorded in the offering documents.')}</span></p>
</div>
</section>"""


# ---------------------------------------------------------------- 7 · client portal
def portal():
    F = [('chat', 'Direct messaging', 'A named contact at I\'ECO, one message away, with the whole conversation kept in one place.'),
         ('track', 'Deal tracking', 'Every deal you have with I\'ECO, stage by stage: what is done, what is happening now and what comes next.'),
         ('docs', 'Reporting and documents', 'Statements, letters, audited accounts and every signed document, each exactly as issued and ready to download.'),
         ('cal', 'Your timeline', 'Key dates, deadlines and anything that needs your attention, in date order.'),
         ('clock', 'Open at any hour', 'Sign in from any device, 24 hours a day, without waiting for office hours.'),
         ('lock', 'Private by design', 'Access is by invitation only. Each partner sees their own information and nothing else.')]
    feats = ''.join(f'<li style="--i: {i}">{ico(IC[k])}<div><b>{T(t)}</b><p>{T(d)}</p></div></li>' for i, (k, t, d) in enumerate(F))
    return f"""<section id="portal" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Client portal')}{h2('One private place for every partner')}
<p class="vx-p">{T('Every partner has a private, secure portal that brings the whole relationship with I\'ECO into one place: your deals and their progress, your reporting and documents, your timeline and a direct line to your contact. It is there so that you never have to ask where something stands.')}</p></div>
<figure class="cp-glimpse cp-glimpse--lt cp-glimpse--wide vx-reveal">
<div class="cp-glimpse-f"><img src="{UP}assets/media/portal-glimpse.jpg" alt="{A('The client portal, showing a deal, its stages, next steps and documents, with the edges softened')}" width="1800" height="1104" loading="lazy" decoding="async"></div>
<figcaption>{T('Client portal · illustrative view with sample data.')}</figcaption>
</figure>
<ul class="pf-list pf-list--lt pf-list--grid" data-rv>{feats}</ul>
<p class="pf-note pf-note--c">{T('Access is by invitation. Each partner signs in with their own email address and a one-time code.')}</p>
</div>
</section>"""


# ---------------------------------------------------------------- 8 · seed partners: the brief and the form
def seed():
    steps = ''.join(f'<li style="--i: {i}"><span>{i + 1}</span><b>{T(t)}</b><em>{T(d)}</em></li>' for i, (t, d) in enumerate([
        ('Register', 'Tell us who you are, in two minutes.'),
        ('A call with the founders', 'We walk through the fund, the platform and the plan.'),
        ('Documents under NDA', 'Founding terms, structure and the full brief, in writing.'),
    ]))
    parts = [
        ('What we are building', [T('I\'ECO Capital is a global macro fund in formation, with two desks: a futures desk trading CME micro futures on traditional markets, and a digital assets desk trading Bitcoin, Ether and Solana futures listed on CME.'),
                                  T('VECTOR is the platform it runs on, built in-house: research, risk control and a complete record of every decision, in one environment.')]),
        ('Why now', [T('Investors increasingly back managers who can show their discipline, not just describe it. Every decision in our record is journalled, with its reasoning, and can be checked.'),
                     T('Founding terms exist only at the beginning. Seed partners join before the track record, with full sight of how it is being built.')]),
        ('What we are looking for', [T('A small group of professional investors who back the strategy from day one, bring patience and relevant networks, and value evidence over promises.'),
                                     T('Seed capital completes the platform and launches I\'ECO Capital on an established, regulated fund platform with an independent administrator, auditor and custodian.')]),
        ('What seed partners receive', [T('Founding terms in I\'ECO Capital: preferential economics in recognition of an early commitment, set out in the offering documents.'),
                                        T('Priority access to capacity as the fund grows, and direct access to the team.'),
                                        T('The same independent, regular reporting as every investor, in the client portal.')]),
    ]
    sec = ''.join(f'<div class="sp-s"><span class="sp-n">{i + 1:02d}</span><div><h3>{T(t)}</h3>{"".join(f"<p>{x}</p>" for x in xs)}</div></div>' for i, (t, xs) in enumerate(parts))
    return f"""<section id="seed" class="vx-sec vx-sec--seed">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Seed partners')}{h2('Backing I\'ECO Capital from day one')}
<p class="vx-p">{T('We are looking for a small number of partners who understand what is being built and want to be part of it from the start. The brief below sets out the proposal; the full version is shared under NDA.')}</p></div>
<ol class="cp-steps cp-steps--light" data-rv>{steps}</ol>
<div class="sp">
<div class="sp-doc vx-reveal">
<div class="sp-top"><span class="sp-mark">I\'ECO CAPITAL</span><span>{T('Seed partner brief')}</span><span class="sp-conf">{T('Confidential · professional investors only')}</span></div>
<blockquote class="sp-q">{T('Markets reward discipline more than prediction.')}</blockquote>
<p class="sp-lead">{T('I\'ECO Capital is built to make that discipline systematic: rules decided in advance, a platform that enforces them and a record that can be checked. We start in the most liquid futures markets in the world and expand step by step, only once each step is proven.')}</p>
<div class="sp-body">{sec}</div>
<div class="sp-sign"><div><b>{T('I\'ECO Holdings')}</b><span>{T('100 Bishopsgate, London')}</span></div>
<div class="sp-cta"><a class="vx-btn--dark" href="#seed-form">{T('Register interest')}</a><a class="vx-btn--outline" href="connect.html?for=seed#book">{T('Book a call')}</a></div></div>
</div>
<div class="sp-side" id="seed-form"><div class="sp-sh"><h3>{T('Register interest')}</h3><p>{T('For professional investors only. Every registration is read by the founding team.')}</p></div>{seed_form()}</div>
</div>
<p class="seed-legal">{T('This section is directed only at investment professionals and certified high-net-worth or sophisticated investors. I\'ECO Capital is in formation and does not currently manage third-party capital. Nothing on this page is an offer or solicitation to invest, and any investment will be made solely on the basis of the offering documents.')}</p>
</div>
</section>"""


# ---------------------------------------------------------------- assemble
s = open(PATH, encoding='utf-8').read()
src = open(os.path.join(os.path.dirname(PATH) or '.', 'what-we-do.html'), encoding='utf-8').read()
i = src.index('<svg class="orbit"')
ORBIT = src[i:src.index('</svg>', i) + 6]

body = '\n\n'.join([hero(ORBIT), overview(), vx_axo.build(), why(), reporting(), portal(), seed()])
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
