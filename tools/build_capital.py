"""The I'ECO Capital page (fifth edition, 12 Dec 2026).

A fund in formation, set out the way a careful investor would want to read it: what is being built,
how it is organised, why it deserves backing, the rules it runs on, what partners receive, and how to
take part. One centrepiece drawing (the building, an exploded axonometric), words over screenshots,
and the honest stage stated up front.

Order: hero → what we are building (with where we are) → the structure → why I'ECO Capital (five
pillars, the strategy folded in) → the rules → reporting → client portal → seed partners → legal.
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
    'cal': '<rect x="5" y="7" width="22" height="20" rx="2"/><path d="M5 13h22M11 4v6M21 4v6M10 18h3M15 18h3M20 18h2M10 22h3M15 22h3"/>',
}


# ---------------------------------------------------------------- 1 · hero
def hero(orbit):
    return f"""<section id="top" class="hero" style="background: #001501; color: #FFFFFF; position: relative; overflow: hidden">
<div class="hero-art" style="position: absolute; right: -160px; top: -220px">{orbit}</div>
<div style="position: relative; max-width: 1200px; margin: 0 auto; padding: 200px 32px 112px; display: flex; flex-direction: column; gap: 24px">
<div class="vx-eb" style="color: #20CE88"><span style="background: #20CE88"></span>{T('Money management')}</div>
<h1 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: clamp(54px, 7vw, 92px); line-height: 1.02; font-weight: 500; letter-spacing: -0.01em">{T('I’ECO Capital')}</h1>
<p class="cp-kick">{T('A global macro fund, in formation.')}</p>
<p style="margin: 0; max-width: 720px; font-size: 20px; line-height: 1.65; color: #DCE5DD">{T('Built on I’ECO’s advisory work in emerging markets, I’ECO Capital will trade the world’s most liquid futures markets, with discipline as the edge and every decision on the record from day one.')}</p>
<div class="cp-status"><i></i>{T('Seeking seed partners · London')}</div>
<div style="display: flex; gap: 14px; flex-wrap: wrap; margin-top: 6px">
<a class="vx-btn vx-btn--light" href="#seed-form">{T('Request the seed brief')}</a>
<a class="vx-btn vx-btn--line" href="#structure">{T('How it is built')}</a>
</div>
</div>
</section>"""


# ---------------------------------------------------------------- 2 · what we are building, and where we are
def overview():
    COLS = [
        ('globe', 'What we do', 'We are building a global macro fund. It will trade exchange-traded futures across equity indices, interest rates, currencies, energy and metals: the deepest and most liquid markets in the world.'),
        ('aim', 'What we aim for', 'To grow partners’ capital steadily, with risk decided in advance, and to earn institutional trust the only way it can be earned: with a record that is independently valued, audited and open to inspection.'),
        ('layers', 'How we are set out', 'One fund, run on one platform we built ourselves, with a research desk, a risk function that answers to the board, and a board above them all. Custody, valuation and audit sit outside the firm.'),
    ]
    cols = ''.join(f'<li style="--i: {i}">{ico(IC[k])}<h3>{T(t)}</h3><p>{T(d)}</p></li>' for i, (k, t, d) in enumerate(COLS))
    FACTS = [('Strategy', 'Global macro'), ('Instruments', 'Exchange-traded futures'), ('Liquidity', 'Daily, centrally cleared'),
             ('Platform', 'VECTOR, built in-house'), ('Base', 'London'), ('Status', 'In formation')]
    facts = ''.join(f'<div><dt>{T(a)}</dt><dd>{T(b)}</dd></div>' for a, b in FACTS)
    STEPS = [
        ('done', 'chip', 'The platform', 'VECTOR is built: research, risk control and record-keeping in one environment.', 'Complete'),
        ('next', 'coins', 'Our own capital', 'The firm’s own capital goes in first, and starts the record.', 'In preparation'),
        ('talk', 'people', 'Seed partners', 'A small group of partners backs the fund on founding terms.', 'In conversation'),
        ('', 'shield', 'Regulated set-up', 'The fund is established on a regulated platform; administrator, auditor and broker are appointed.', 'Planned'),
        ('', 'flag', 'Fund launch', 'The fund opens to its first investors.', 'Planned'),
        ('', 'record', 'Audited record', 'An audited track record opens the fund to institutional capital.', 'The goal'),
    ]
    items = ''.join(
        f'<li class="wh-s{" wh-s--" + st if st else ""}" style="--i: {i}"{f" data-here=\"{A('We are here')}\"" if st == "next" else ""}><span class="wh-ic">{ico(IC[k])}</span>'
        f'<span class="wh-tag">{TICK if st == "done" else ""}{T(tag)}</span><b>{T(t)}</b><p>{T(d)}</p></li>'
        for i, (st, k, t, d, tag) in enumerate(STEPS))
    return f"""<section id="overview" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('What we are building')}{h2('A fund, a platform and a set of rules')}
<p class="vx-p">{T('I’ECO Capital is the investment arm of I’ECO Holdings, now in formation. This page sets out plainly what we are building, how it is organised and how far along we are.')}</p></div>
<ul class="ov-cols" data-rv>{cols}</ul>
<dl class="ov-facts vx-reveal" aria-label="{A('At a glance')}">{facts}</dl>
<div class="wh" id="journey">
<div class="wh-head vx-reveal"><h3>{T('Where we are')}</h3>
<p>{T('The platform is built. The next step is to commit our own capital, and we are opening conversations with seed partners now. Nothing on this page is an offer to invest in a running fund.')}</p></div>
<div class="wh-track" data-rv>
<div class="wh-rail"><i></i><span class="wh-pin"><em>{T('We are here')}</em></span></div>
<ol class="wh-steps">{items}</ol>
</div>
<p class="wh-note">{T('Indicative sequence. Timing depends on regulatory and third-party approvals.')}</p>
</div>
</div>
</section>"""


# ---------------------------------------------------------------- 4 · why I'ECO Capital: five pillars
def v_fund():
    cx, cy, r = 210, 172, 118
    names = ['Equity indices', 'Rates', 'Currencies', 'Energy', 'Metals']
    nodes = ''
    for i, n in enumerate(names):
        a = math.radians(-90 + i * 72)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        lx, ly = cx + (r + 22) * math.cos(a), cy + (r + 22) * math.sin(a)
        anc = 'middle' if abs(math.cos(a)) < 0.3 else ('start' if math.cos(a) > 0 else 'end')
        nodes += (f'<g class="wv-node" style="--k: {i}"><path d="M{cx} {cy}L{x:.1f} {y:.1f}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="6"/>'
                  f'<text x="{lx:.1f}" y="{ly + (4 if anc != "middle" else (-2 if math.sin(a) < 0 else 12)):.1f}" text-anchor="{anc}">{T(n)}</text></g>')
    return (f'<svg class="wv wv-fund" viewBox="0 0 420 344" role="img" aria-label="{A("Five market groups around one global macro book")}">'
            f'<circle class="wv-ring" cx="{cx}" cy="{cy}" r="{r}"/><circle class="wv-ring wv-ring--in" cx="{cx}" cy="{cy}" r="74"/>{nodes}'
            f'<circle class="wv-core" cx="{cx}" cy="{cy}" r="50"/><text class="wv-ct" x="{cx}" y="{cy - 3}" text-anchor="middle">{T("Global")}</text><text class="wv-ct" x="{cx}" y="{cy + 17}" text-anchor="middle">{T("macro")}</text></svg>')


def v_intel():
    src = ['Prices', 'Policy', 'News', 'Positioning', 'On the ground']
    rows = ''
    for i, n in enumerate(src):
        y = 34 + i * 62
        rows += (f'<g class="wv-src" style="--k: {i}"><rect x="6" y="{y - 17}" width="132" height="34" rx="3"/><text x="72" y="{y + 4.5}" text-anchor="middle">{T(n)}</text>'
                 f'<path class="wv-flow" d="M138 {y}C200 {y} 200 158 262 158"/></g>')
    return (f'<svg class="wv wv-intel" viewBox="0 0 420 316" role="img" aria-label="{A("Five sources of information meet at the desk, which forms one view and sends it to the risk check")}">{rows}'
            f'<circle class="wv-core" cx="300" cy="158" r="40"/><text class="wv-ct" x="300" y="154" text-anchor="middle">{T("Desk")}</text><text class="wv-ct" x="300" y="173" text-anchor="middle">{T("view")}</text>'
            f'<path class="wv-flow wv-flow--out" d="M340 158H408"/><path class="wv-arrow" d="m400 151 9 7-9 7"/><text class="wv-cap" x="376" y="214" text-anchor="middle">{T("to the risk check")}</text></svg>')


def v_risk():
    gates = ['Size', 'Exit', 'Correlation', 'Daily limit']
    g = ''
    for i, n in enumerate(gates):
        x = 80 + i * 88
        g += (f'<g class="wv-gate" style="--k: {i}"><path d="M{x} 96V220"/><circle cx="{x}" cy="78" r="13"/><path class="wv-tick" d="m{x - 5.5} 78.500 4 4 7-8"/>'
              f'<text x="{x}" y="246" text-anchor="middle">{T(n)}</text></g>')
    return (f'<svg class="wv wv-risk" viewBox="0 0 420 300" role="img" aria-label="{A("Every order passes four checks before it reaches the market")}">'
            f'<path class="wv-track" d="M22 158H398"/>{g}<circle class="wv-dot" cx="22" cy="158" r="7"/>'
            f'<text class="wv-end" x="22" y="134" text-anchor="start">{T("Order")}</text><text class="wv-end" x="398" y="134" text-anchor="end">{T("Market")}</text>'
            f'<text class="wv-cap" x="210" y="288" text-anchor="middle">{T("Four checks on every order, set by the board")}</text></svg>')


def why():
    chips = ''.join(f'<li>{T(x)}</li>' for x in ['Equity indices', 'Rates', 'Currencies', 'Energy', 'Metals'])
    P = [
        ('The fund', 'In formation', 'A global macro fund in the most liquid markets',
         [T('The fund will express macro views on growth, inflation, policy and flows through exchange-traded futures on the deepest markets in the world, with central clearing and daily liquidity. No private positions, no lock-ups on the portfolio, nothing that cannot be exited cleanly.'),
          T('Alongside the core book, a small research allocation studies digital assets and event markets. It is separately capitalised, runs under the same rules, and scales only if it proves itself.')],
         v_fund(), ''),
        ('The platform', 'Built in-house', 'VECTOR, our own platform',
         [T('Rather than renting a stack of third-party tools, we built our own: one environment where research, risk control and the decision record live together, protected by post-quantum encryption. It is how the rules are enforced rather than merely promised.'),
          T('VECTOR is proprietary, and what it watches and how it decides stay inside the firm. We demonstrate it to qualified partners in person, not on a website.')],
         f'<figure class="cp-glimpse wy-glimpse"><div class="cp-glimpse-f"><img src="{UP}assets/media/vector-glimpse.jpg" alt="{A("A deliberately blurred view of the VECTOR platform")}" width="1800" height="1104" loading="lazy" decoding="async"></div><figcaption>{T("VECTOR · shown to qualified partners on request.")}</figcaption></figure>',
         f'<a class="cp-peek-cta" href="connect.html?for=seed#book">{T("Book a demonstration")}</a>'),
        ('The intelligence desk', 'In development', 'A research desk with a view from the ground',
         [T('The desk will bring prices, policy, news and positioning together with what I’ECO’s advisory business sees first-hand in emerging markets: how banks are funding themselves, where capital is moving and what regulators are doing.'),
          T('Its job is to form views and to challenge them. It does not place trades, and no view reaches the portfolio without passing the risk rules.')],
         v_intel(), ''),
        ('Risk management', 'Enforced by the platform', 'Risk decided before the trade',
         [T('Limits are set by the board and enforced by the platform on every order: position size, exit level, correlation and daily loss. Risk answers to the board, not to the trading desk.'),
          T('Custody, valuation and audit will sit outside the firm, so the discipline never depends on trust alone.')],
         v_risk(), f'<a class="cp-peek-cta" href="#rules">{T("Read the rules")}</a>'),
        ('The team', 'In place', 'Built by the team behind I’ECO Holdings',
         [T('I’ECO Holdings arranges financing for banks and financial institutions in emerging and frontier markets. That work is where the fund’s standing view of currencies, rates, commodities and policy comes from: earned client by client, not bought from a terminal.'),
          T('The same team, the same London base and the same standard of documentation now stand behind I’ECO Capital.')],
         f'<dl class="wy-cred"><div style="--k: 0"><dt>$258M</dt><dd>{T("arranged across I’ECO’s five latest advisory transactions")}</dd></div>'
         f'<div style="--k: 1"><dt>{T("Emerging markets")}</dt><dd>{T("banks and financial institutions, financed deal by deal")}</dd></div>'
         f'<div style="--k: 2"><dt>{T("London")}</dt><dd>{T("100 Bishopsgate, registered in England")}</dd></div></dl>', ''),
    ]
    tabs = ''.join(f'<button type="button" role="tab" id="wy-t{i}" aria-controls="wy-p{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">'
                   f'<span class="wy-n">0{i + 1}</span><span class="wy-l"><b>{T(n)}</b><em>{T(st)}</em></span><i></i></button>' for i, (n, st, *_) in enumerate(P))
    panes = ''.join(
        f'<div class="wy-pane{" on" if i == 0 else ""}" role="tabpanel" id="wy-p{i}" aria-labelledby="wy-t{i}"{"" if i == 0 else " hidden"}>'
        f'<div class="wy-text"><span class="wy-st">{T(st)}</span><h3>{T(t)}</h3>{"".join(f"<p>{x}</p>" for x in ps)}{f"<ul class=\"cp-chips\" aria-label=\"{A("Markets")}\">{chips}</ul>" if i == 0 else ""}{cta}</div>'
        f'<div class="wy-vis">{vis}</div></div>'
        for i, (n, st, t, ps, vis, cta) in enumerate(P))
    return f"""<section id="why" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Why I’ECO Capital')}{h2('What stands behind the fund')}
<p class="vx-p">{T('Five things, each of which can be inspected: the fund and its strategy, the platform it runs on, the research that informs it, the risk discipline that constrains it and the people responsible for it.')}</p></div>
<div class="wy vx-reveal" data-wy>
<div class="wy-tabs" role="tablist" aria-label="{A('Why I’ECO Capital')}">{tabs}</div>
<div class="wy-panes">{panes}</div>
</div>
</div>
</section>"""


# ---------------------------------------------------------------- 5 · the rules
def rules():
    RULES = [
        ('Every position is sized to its volatility', 'A calm market and a violent one never carry the same weight.',
         'Before any order, the platform measures how far the market typically moves and sizes the position so that an ordinary day costs the same small, fixed share of capital, whatever the market.',
         'One volatile market dominating the book.'),
        ('The exit is set before the entry', 'We decide where we are wrong while we are still objective.',
         'No order is accepted without a stop and a target attached. The level at which the idea has failed is written down first, and it is never moved further away afterwards.',
         'Negotiating with a losing position.'),
        ('Correlated ideas share one cap', 'Positions that move together count as one.',
         'Markets that tend to rise and fall together are grouped, and the group has a single risk limit. A second trade on the same theme draws on the same allowance, not a new one.',
         'Five trades that are secretly one trade.'),
        ('A daily loss limit cuts risk automatically', 'A bad day ends early, by rule.',
         'If the day’s losses reach a set threshold, the platform reduces exposure and blocks new risk until the next session. The decision belongs to the rule, not to the person having the bad day.',
         'One bad day becoming a bad month.'),
        ('The person who trades cannot move cash', 'Trading and custody are kept apart.',
         'Assets will sit with the broker, values will come from the administrator and the accounts will be examined by the auditor. The trading team can place orders and nothing else.',
         'Any reliance on trust alone.'),
        ('Only the board can change a rule', 'Limits are not adjusted at the desk.',
         'The mandate and every limit are approved by the board. Changing one takes a recorded board decision, made away from the market, and partners are told when it happens.',
         'Rules bending when they become inconvenient.'),
    ]
    cards = ''.join(
        f'<li class="rl" style="--i: {i}"><button type="button" class="rl-c" aria-expanded="false"><span class="rl-in">'
        f'<span class="rl-f"><em>{T("Rule")} 0{i + 1}</em><b>{T(t)}</b><span class="rl-s">{T(sub)}</span><i class="rl-hint" aria-hidden="true">{T("How it works")}</i></span>'
        f'<span class="rl-b"><em>{T("In practice")}</em><span class="rl-p">{T(d)}</span><span class="rl-pv"><em>{T("What it prevents")}</em>{T(pv)}</span></span></span></button></li>'
        for i, (t, sub, d, pv) in enumerate(RULES))
    return f"""<section id="rules" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('The rules', True)}{h2('Risk, decided in advance', True)}
<p class="vx-p vx-p--dark">{T('Six rules, enforced by the platform on every order and owned by the board. Each exists to prevent something specific. Turn a card over to see how it works in practice.')}</p></div>
<ul class="rl-grid rl-grid--6" data-rv>{cards}</ul>
</div>
</section>"""


# ---------------------------------------------------------------- 6 · reporting: a year at a glance
def reporting():
    months = [T(x) for x in ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')]
    tracks = [('Monthly', 'Capital account statement and NAV, from the independent administrator', 'm', list(range(12))),
              ('Quarterly', 'Investor letter with performance attribution, risk review and market outlook', 'q', [0, 3, 6, 9]),
              ('Annually', 'Audited financial statements for the prior year', 'a', [3])]
    grid = ''.join(f'<div class="ry-row"><div class="ry-l"><i class="ry-{c}"></i><b>{T(a)}</b><span>{T(b)}</span></div><div class="ry-cells">{"".join(f"<span class=\"{"on" if k in ks else ""}\" style=\"--k: {k}\"></span>" for k in range(12))}</div></div>' for a, b, c, ks in tracks)
    return f"""<section id="reporting" class="vx-sec" style="background: #FFFFFF; color: #1E2B20">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Reporting')}{h2('What partners will receive, and when')}
<p class="vx-p">{T('Partners will receive independent reporting on a fixed schedule, not a trading screen. The numbers reach you from the administrator and the auditor, not from us.')}</p></div>
<div class="ry ry--light" data-rv><div class="ry-head"><h3>{T('A year of reporting')}</h3><p>{T('Investors don’t need a live screen to trust their capital. They need independent, regular and clear reporting, and one place to find it.')}</p></div>
<div class="ry-scroll"><div class="ry-grid"><div class="ry-row ry-row--m"><div class="ry-l"></div><div class="ry-cells">{''.join(f'<span>{m}</span>' for m in months)}</div></div>{grid}
</div></div>
<p class="ry-note">{T('Statements and letters are issued after each period closes; audited accounts follow the financial year end.')}</p></div>
</div>
</section>"""


# ---------------------------------------------------------------- 7 · client portal
def portal():
    F = [('chat', 'Direct messaging', 'A named contact at I’ECO, one message away, with the whole conversation kept in one place.'),
         ('first', 'Deals before anyone else', 'When I’ECO advises on a new transaction, portal clients see it first and can register interest in one step.'),
         ('docs', 'Reporting and documents', 'Monthly statements, quarterly letters, audited accounts and every signed document, each exactly as issued.'),
         ('cal', 'Your timeline', 'What is due, what is coming and what needs your attention, in date order.')]
    feats = ''.join(f'<li style="--i: {i}">{ico(IC[k])}<div><b>{T(t)}</b><p>{T(d)}</p></div></li>' for i, (k, t, d) in enumerate(F))
    return f"""<section id="portal" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in cp-peek cp-peek--rev">
<figure class="cp-glimpse cp-glimpse--l vx-reveal">
<div class="cp-glimpse-f"><img src="{UP}assets/media/portal-glimpse.jpg" alt="{A('A deliberately blurred view of the client portal')}" width="1800" height="1054" loading="lazy" decoding="async"></div>
<figcaption>{T('Client portal · illustrative view, deliberately blurred.')}</figcaption>
</figure>
<div class="cp-peek-t cp-peek-t--dark vx-reveal">
{eb('Client portal', True)}{h2('One private place for every partner', True)}
<p>{T('Every partner will have a private, secure portal. It is not a trading screen: it does not show positions or a live valuation of your capital. Valuations arrive monthly, from the administrator. The portal is where the relationship itself is run.')}</p>
<ul class="pf-list" data-rv>{feats}</ul>
<p class="pf-note">{T('The portal is in development and will open to partners at launch.')}</p>
</div>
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
        ('What we are building', [T('I’ECO Capital is a global macro fund in formation: exchange-traded futures at the core, with a small, separately capitalised digital research allocation alongside.'),
                                  T('VECTOR is the platform it runs on, built in-house: research, risk control and a complete record of every decision, in one environment.')]),
        ('Why now', [T('Investors increasingly back managers who can show their discipline, not just describe it. Our record starts with our own capital, and every decision in it is evidenced.'),
                     T('Founding terms exist only at the beginning. Seed partners join before the track record, with full sight of how it is being built.')]),
        ('What we are looking for', [T('A small group of professional investors who back the strategy from day one, bring patience and relevant networks, and value evidence over promises.'),
                                     T('Seed capital completes the platform and launches I’ECO Capital on an established, regulated fund platform with an independent administrator and auditor.')]),
        ('What seed partners receive', [T('Founding terms in I’ECO Capital: preferential economics in recognition of an early commitment, set out in the offering documents.'),
                                        T('Priority access to capacity as the fund grows, and direct access to the team.'),
                                        T('The same independent, regular reporting as every investor, in the client portal.')]),
    ]
    sec = ''.join(f'<div class="sp-s"><span class="sp-n">{i + 1:02d}</span><div><h3>{T(t)}</h3>{"".join(f"<p>{x}</p>" for x in xs)}</div></div>' for i, (t, xs) in enumerate(parts))
    return f"""<section id="seed" class="vx-sec vx-sec--seed">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Seed partners')}{h2('Backing I’ECO Capital from day one')}
<p class="vx-p">{T('We are looking for a small number of partners who understand what is being built and want to be part of it from the start. The brief below sets out the proposal; the full version is shared under NDA.')}</p></div>
<ol class="cp-steps cp-steps--light" data-rv>{steps}</ol>
<div class="sp">
<div class="sp-doc vx-reveal">
<div class="sp-top"><span class="sp-mark">I’ECO CAPITAL</span><span>{T('Seed partner brief')}</span><span class="sp-conf">{T('Confidential · professional investors only')}</span></div>
<blockquote class="sp-q">{T('Markets reward discipline more than prediction.')}</blockquote>
<p class="sp-lead">{T('I’ECO Capital is built to make that discipline systematic: rules decided in advance, a platform that enforces them and a record that can be checked. We start with our own capital in the most liquid markets in the world and expand step by step, only once each step is proven.')}</p>
<div class="sp-body">{sec}</div>
<div class="sp-sign"><div><b>{T('I’ECO Holdings')}</b><span>{T('100 Bishopsgate, London')}</span></div>
<div class="sp-cta"><a class="vx-btn--dark" href="#seed-form">{T('Register interest')}</a><a class="vx-btn--outline" href="connect.html?for=seed#book">{T('Book a call')}</a></div></div>
</div>
<div class="sp-side" id="seed-form"><div class="sp-sh"><h3>{T('Register interest')}</h3><p>{T('For professional investors only. Every registration is read by the founding team.')}</p></div>{seed_form()}</div>
</div>
<p class="seed-legal">{T('This section is directed only at investment professionals and certified high-net-worth or sophisticated investors. I’ECO Capital is in formation and does not currently manage third-party capital. Nothing on this page is an offer or solicitation to invest, and any investment will be made solely on the basis of the offering documents.')}</p>
</div>
</section>"""


# ---------------------------------------------------------------- assemble
s = open(PATH, encoding='utf-8').read()
src = open(os.path.join(os.path.dirname(PATH) or '.', 'what-we-do.html'), encoding='utf-8').read()
i = src.index('<svg class="orbit"')
ORBIT = src[i:src.index('</svg>', i) + 6]

body = '\n\n'.join([hero(ORBIT), overview(), vx_axo.build(), why(), rules(), reporting(), portal(), seed()])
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
