"""VECTOR page, second edition (9 Dec 2026). Replaces the Money management page body.

Order, as an investor reads it:
  hero (the site's standard hero) → what VECTOR is → the two desks and how they work together
  → inside the platform (guided tour of the trading floor) → how we manage risk (with a comparative stress test)
  → I'ECO Capital (the house and its routes) → the client portal (guided tour) → seed partners → contact.

Every interface on the page is an illustrative recreation with example figures, and says so.
Usage: python3 tools/build_vector.py money-management.html"""
import math, random, re, sys

PATH = sys.argv[1]
s = open(PATH, encoding='utf-8').read()


def eb(text, dark=False):
    c = '#20CE88' if dark else '#0F6B45'
    return f'<div class="vx-eb" style="color: {c}"><span style="background: {c}"></span>{text}</div>'


def h2(text, dark=False):
    return f'<h2 class="vx-h2" style="color: {"#FFFFFF" if dark else "#001501"}">{text}</h2>'


TICK = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 6.2 5 8.6 9.6 3.6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'

# ================================================================= hero: the standard site hero
ORBIT = s[s.index('<div class="hero-art"'):s.index('</div>', s.index('<div class="hero-art"')) + 6] if '<div class="hero-art"' in s else ''
if not ORBIT:
    wwd = open('what-we-do.html', encoding='utf-8').read()
    i = wwd.index('<div class="hero-art"')
    ORBIT = wwd[i:wwd.index('</div>', i) + 6]
BTN = 'display: inline-flex; align-items: center; min-height: 58px; padding: 0 36px; text-decoration: none; text-transform: uppercase; letter-spacing: 2.5px; font-size: 13px; font-weight: 500'
hero = f"""<section id="top" class="hero" style="background: #001501; color: #FFFFFF; position: relative; overflow: hidden">
{ORBIT}
<div style="position: relative; max-width: 1200px; margin: 0 auto; padding: 200px 32px 112px; display: flex; flex-direction: column; gap: 24px">
<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88">Money management</div>
<h1 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 84px; line-height: 1.02; font-weight: 400; letter-spacing: -0.01em">VECTOR</h1>
<div style="font-family: 'Cormorant Garamond', Georgia, serif; font-style: italic; font-size: 28px; line-height: 1.2; color: #20CE88; letter-spacing: -0.01em">Intelligence. Discipline. Evidence.</div>
<p style="margin: 0; max-width: 720px; font-size: 20px; line-height: 1.65; color: #DCE5DD">Quantum-resistant intelligence software for money management. VECTOR brings market intelligence, risk control and a complete record of every decision into one secure environment.</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px">
<a class="vx-btn vx-btn--light" href="#seed" style="{BTN}">Register interest</a>
<a class="vx-btn vx-btn--line" href="#platform" style="{BTN}">Explore the platform</a>
</div>
</div>
</section>"""

# ================================================================= what VECTOR is: the Today screen
steps = [
    ('Intelligence', 'Prices, news, positioning and the economic calendar arrive in one timestamped view. AI-assisted research sums up what matters as it happens, so every decision starts from the same evidence.'),
    ('Discipline', 'Before any order, VECTOR sizes the position to its volatility and checks it against per-trade, portfolio and correlated-theme limits. Judgement chooses the direction; the rules decide how much.'),
    ('Evidence', 'Every decision is logged with its reasoning and reconciled daily against the broker’s own statements, building a track record that can be verified independently.'),
]
today = f"""<div class="vo" aria-hidden="true">
<div class="vo-top"><span class="vo-logo"><i>V</i>VECTOR</span><span class="vo-nav"><b>Today</b><span>Trade</span><span>Portfolio</span><span>Team</span></span><span class="vo-sec"><svg viewBox="0 0 12 14"><path d="M3 6V4a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" stroke-width="1.3"/><rect x="1.5" y="6" width="9" height="7" rx="1.5" fill="currentColor"/></svg>Encrypted session</span></div>
<div class="vo-hi">Tuesday 8 December<b>Good morning. Here is the desk at a glance.</b></div>
<div class="vo-grid">
<div class="vo-z" data-z="0"><div class="vo-k">Morning brief</div>
<div class="vo-news"><span>Macro</span>Central bank holds rates; guidance softer than expected<em>07:02</em></div>
<div class="vo-news"><span>Calendar</span>Inflation data due 13:30 UK time<em>07:15</em></div>
<div class="vo-news"><span>Positioning</span>Speculative length in euro futures is stretched<em>07:31</em></div>
<div class="vo-ai"><b>Research summary</b>Softer guidance meets stretched positioning. Four sources, each timestamped.</div></div>
<div class="vo-z" data-z="1"><div class="vo-k">Risk today</div>
<div class="vo-ring"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="48" stroke="rgba(255,255,255,.08)" stroke-width="10" fill="none"/><circle class="vo-arc" cx="60" cy="60" r="48" stroke="#20CE88" stroke-width="10" fill="none" pathLength="100" stroke-dasharray="38 100" transform="rotate(-90 60 60)"/></svg><div><b>38%</b><span>of today’s loss limit in use</span></div></div>
<div class="vo-lim"><span>Per-trade limit</span><i style="--w: 46%"></i></div>
<div class="vo-lim"><span>Portfolio limit</span><i style="--w: 61%"></i></div>
<div class="vo-lim"><span>Correlated themes</span><i style="--w: 72%"></i></div>
<div class="vo-ok">{TICK}All limits respected</div></div>
<div class="vo-z" data-z="2"><div class="vo-k">Journal</div>
<div class="vo-log"><em>06:58</em><b>View recorded</b>Euro: pullback risk on softer guidance</div>
<div class="vo-log"><em>07:40</em><b>Order checked</b>Size set by volatility, four limits passed</div>
<div class="vo-log"><em>17:30</em><b>Reconciled</b>Positions and cash match the broker</div>
<div class="vo-ok">{TICK}Record complete</div></div>
</div>
</div>"""
about = f"""<section id="about" class="vx-sec" style="background: #FFFFFF">
<div class="vx-in">
<div class="ab">
<div class="ab-txt vx-reveal">{eb('What VECTOR is')}{h2('Intelligence software for money management')}
<p class="vx-p">VECTOR is the software I\'ECO is building to manage money with discipline. It brings market intelligence, risk control and a complete record of every decision into one secure environment: first for our own fund, I\'ECO Capital, and in time for investment managers and hedge funds who look after client funds.</p>
<p class="vx-p">It grows out of our advisory work. I\'ECO works with commercial banks and development finance institutions around the world, which means reading currencies, rates, commodities and policy every day. VECTOR turns that understanding into a structured, repeatable process.</p>
<p class="vx-p">Client funds call for security that lasts. VECTOR is designed around the post-quantum encryption standards published by NIST in 2024, so strategies, positions and client data stay protected as computing power advances. It already runs on dedicated London infrastructure, with an institutional brokerage account in place.</p>
</div>
<figure class="ab-fig vx-reveal" style="--d: 120ms">{today}<figcaption>The Today screen, recreated with example content.</figcaption></figure>
</div>
<ol class="ab-steps" role="tablist" aria-label="How VECTOR works">{''.join(f'<li><button type="button" role="tab" data-z="{i}" aria-selected="{"true" if i == 0 else "false"}"><span class="ab-n">{i + 1}</span><b>{a}</b><span class="ab-d">{b}</span><span class="ab-bar" aria-hidden="true"></span></button></li>' for i, (a, b) in enumerate(steps))}</ol>
</div>
</section>"""

# ================================================================= the two desks
macro_rows = [('Equity index', '+0.42%', 'up', 'M0 22 L10 18 L20 20 L30 12 L40 14 L50 8 L60 10 L70 4'),
              ('EUR/USD', '−0.18%', 'down', 'M0 8 L10 10 L20 9 L30 14 L40 12 L50 18 L60 16 L70 20'),
              ('US 10-year', '+0.06%', 'up', 'M0 16 L10 14 L20 15 L30 12 L40 13 L50 10 L60 11 L70 9'),
              ('Brent crude', '+1.12%', 'up', 'M0 20 L10 21 L20 16 L30 17 L40 11 L50 12 L60 6 L70 5'),
              ('Gold', '−0.24%', 'down', 'M0 10 L10 9 L20 12 L30 11 L40 15 L50 14 L60 17 L70 16')]
macro = ''.join(f'<div class="ui-row"><span>{n}</span><svg viewBox="0 0 70 26" class="ui-spark {d}"><path d="{p}"/></svg><b class="{d}">{v}</b></div>' for n, v, d, p in macro_rows)
desk_trad = f"""<div class="ui ui--dark" aria-hidden="true"><div class="ui-bar"><i></i><i></i><i></i><span>VECTOR · Global macro futures</span></div>
<div class="ui-body"><div class="ui-cols"><div class="ui-panel"><div class="ui-k">Markets</div>{macro}</div>
<div class="ui-panel"><div class="ui-k">Central bank calendar</div><div class="ui-ev"><span>Fed</span>Rate decision<b>Wed</b></div><div class="ui-ev"><span>ECB</span>Policy meeting<b>Thu</b></div><div class="ui-ev"><span>BoE</span>Minutes<b>Fri</b></div>
<div class="ui-k" style="margin-top: 12px">Positioning</div><div class="ui-gauge"><span style="--w: 72%"></span></div><div class="ui-cap">Speculative length in EUR futures: stretched</div></div></div></div></div>"""
desk_new = """<div class="ui ui--dark" aria-hidden="true"><div class="ui-bar"><i></i><i></i><i></i><span>VECTOR · Digital assets and event markets</span></div>
<div class="ui-body"><div class="ui-cols"><div class="ui-panel"><div class="ui-k">Perpetual futures funding</div>
<div class="ui-hbar"><span>BTC</span><i style="--w: 58%"></i><b>+0.010%</b></div><div class="ui-hbar"><span>ETH</span><i style="--w: 44%"></i><b>+0.008%</b></div><div class="ui-hbar"><span>SOL</span><i class="neg" style="--w: 26%"></i><b>−0.004%</b></div>
<div class="ui-k" style="margin-top: 12px">On-chain flows, 24h</div><div class="ui-cols2">{}</div></div>
<div class="ui-panel"><div class="ui-k">Event markets</div><div class="ui-odds"><span>Rate cut at next meeting</span><div><i style="--w: 62%"></i></div><b>62%</b></div><div class="ui-odds"><span>Inflation below 3% this year</span><div><i style="--w: 41%"></i></div><b>41%</b></div>
<div class="ui-sep"></div><div class="ui-cap">Separate capital · separate limits · separate track record</div></div></div></div></div>""".format(''.join(f'<i style="--h: {h}%"></i>' for h in (40, 62, 35, 78, 54, 90, 46, 68, 30, 58, 74, 50)))
shared = ['Economic conditions', 'Central bank policy', 'Positioning and flows', 'News and the calendar', 'AI-assisted research']
desks = f"""<section id="desks" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Two desks', True)}{h2('Two desks, one intelligence', True)}<p class="vx-p vx-p--dark">VECTOR runs two desks. Both read the world through the same intelligence and work under the same rules, while each keeps its own capital, limits and track record.</p></div>
<div class="dk vx-reveal">
<div class="dk-shared"><div class="dk-sk">Shared by both desks</div><b>The intelligence layer</b><ul>{''.join(f'<li>{x}</li>' for x in shared)}</ul></div>
<svg class="dk-lines" viewBox="0 0 1000 90" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M500 0 V30 C500 55 250 40 250 90"/><path pathLength="1" d="M500 0 V30 C500 55 750 40 750 90"/><circle class="dk-p dk-p1" r="4"/><circle class="dk-p dk-p2" r="4"/></svg>
<div class="vx-desks">
<article class="vx-desk">{desk_trad}<div class="vx-desk-txt"><div class="vx-dk">Traditional markets</div><h3>Global macro futures</h3><p>Our core strategy. We form views on economic conditions, central bank policy, and market positioning and flows, and trade them through the deepest, centrally cleared futures markets: equity indices, currencies, interest rates, energy and precious metals.</p><p class="vx-cap">In the preview: the macro board, with markets, the central bank calendar and positioning side by side.</p></div></article>
<article class="vx-desk">{desk_new}<div class="vx-desk-txt"><div class="vx-dk">Non-traditional markets</div><h3>Digital assets and event markets</h3><p>A research-led desk for newer markets: crypto perpetual futures, on-chain activity and prediction markets. It reads the same macro intelligence, alongside data of its own: funding rates, on-chain flows and event probabilities.</p><p class="vx-cap">In the preview: funding rates, on-chain flows and event-market probabilities, tracked on their own.</p></div></article>
</div>
<ul class="dk-how">
<li><b>One view of the world</b><p>A central bank decision moves rates, currencies and digital assets at the same moment. Both desks see it in the same timestamped view, so neither works from a different story.</p></li>
<li><b>The same rules on both sides</b><p>Volatility sizing, loss limits, circuit breakers and the audit trail apply to both desks, each calibrated to its own markets.</p></li>
<li><b>Fully separate books</b><p>Each desk has its own capital, its own risk limits and its own track record. The non-traditional desk only scales once it has proven itself on its own terms.</p></li>
</ul>
</div>
<p class="vx-note">Previews are illustrative. Figures shown are examples, not live data.</p>
</div>
</section>"""

# ================================================================= the platform: the trading floor, recreated
random.seed(7)
wp = [(0, 47000), (24, 20000), (50, 16800), (76, 30000), (102, 42000), (114, 70000), (135, 56000), (152, 98000), (158, 104000), (172, 80000), (184, 117000), (196, 123000), (206, 108000), (220, 72000), (236, 66000), (246, 86000), (252, 80000), (258, 62000), (260, 49800)]


def interp(t):
    for (a, pa), (b, pb) in zip(wp, wp[1:]):
        if a <= t <= b:
            f = (t - a) / (b - a)
            return math.exp(math.log(pa) + (math.log(pb) - math.log(pa)) * f)


N = 261
closes, noise = [], 0.0
for t in range(N):
    noise = noise * 0.75 + random.gauss(0, 0.035)
    closes.append(interp(t) * math.exp(noise))
closes[-1] = 49784
X0, X1, YT, YB = 8, 772, 14, 286
PMAX, PMIN = 140000, 0


def Y(p):
    return YB - (p - PMIN) / (PMAX - PMIN) * (YB - YT)


cw = (X1 - X0) / N
up, dn, vol = [], [], []
prev = closes[0] * 0.98
for i, c in enumerate(closes):
    o = prev
    hi = max(o, c) * (1 + abs(random.gauss(0, 0.025)))
    lo = min(o, c) * (1 - abs(random.gauss(0, 0.025)))
    x = X0 + i * cw + cw / 2
    body = f'M{x:.1f} {Y(hi):.1f}V{Y(lo):.1f}M{x - cw * 0.32:.1f} {min(Y(o), Y(c)):.1f}h{cw * 0.64:.1f}v{max(abs(Y(o) - Y(c)), 0.8):.1f}h{-cw * 0.64:.1f}z'
    (up if c >= o else dn).append(body)
    v = (0.2 + abs(c - o) / o * 6 + random.random() * 0.3) * (1 + (i > 200) * 0.6)
    vol.append(f'M{x - cw * 0.3:.1f} 330V{330 - min(v * 9, 28):.1f}h{cw * 0.6:.1f}V330z')
    prev = c
last_y = Y(closes[-1])
grid_y = ''.join(f'<path d="M{X0} {Y(p):.1f}H{X1}"/>' for p in range(20000, 140001, 20000))
axis = ''.join(f'<text x="{X1 + 8}" y="{Y(p) + 4:.1f}">{p // 1000:.0f}k</text>' for p in range(20000, 140001, 20000))
years = ''.join(f'<text x="{X0 + (k * 52) * cw:.1f}" y="300">{2022 + k}</text>' for k in range(5))
news_marks = [(254, 'FOMC: rates held, softer guidance'), (256, 'Funding turns negative across venues'), (258, 'Open interest falls by a third'), (260, 'Exchange inflows ease')]
marks = ''.join(f'<g class="vp-nm" data-tip="{t}" transform="translate({X0 + i * cw + cw / 2:.1f} {Y(closes[i] * 1.12) - 10:.1f})"><circle r="6"/><text y="3.5">N</text></g>' for i, t in news_marks)
chart = f"""<svg class="vp-chart" viewBox="0 0 840 336" preserveAspectRatio="none" aria-hidden="true">
<g class="vp-grid">{grid_y}</g><g class="vp-ax">{axis}{years}</g>
<path class="vp-up" d="{''.join(up)}"/><path class="vp-dn" d="{''.join(dn)}"/>
<g class="vp-vol">{''.join(vol)}</g>
<path class="vp-last" d="M{X0} {last_y:.1f}H{X1}"/>
<rect x="{X1 + 2}" y="{last_y - 9:.1f}" width="62" height="18" rx="2" class="vp-lastb"/><text x="{X1 + 33}" y="{last_y + 4:.1f}" class="vp-lastt">49,784</text>
<g class="vp-news">{marks}</g>
</svg>"""
tick = [('BTC', '49,784', '+4.46%', 1), ('ETH', '1,488.3', '+3.76%', 1), ('SOL', '61.36', '+2.29%', 1), ('Gold', '3,774.3', '+0.30%', 1), ('Silver', '45.72', '+1.04%', 1), ('Brent', '88.55', '−1.01%', 0), ('WTI', '81.57', '−0.04%', 0)]
ticker = ''.join(f'<span class="vp-tk{" on" if i == 0 else ""}"><b>{a}</b><em>{b}</em><i class="{"up" if u else "down"}">{c}</i></span>' for i, (a, b, c, u) in enumerate(tick))
answer = 'BTC fell 18% from its November high as funding turned negative and open interest dropped by a third: a leverage flush. Exchange inflows eased on Tuesday. For the digital desk, positioning is now light, which lowers the risk of further forced selling. Today’s risk room is 62% available, so any new position must fit what remains.'
team = [('Macro research', 'FOMC tone softer than expected; dollar positioning stretched.', '19:41'),
        ('Digital desk', 'Funding reset after the flush. Watching for a small long.', '19:47'),
        ('Risk', 'Daily room 62% available. No limits breached.', '19:50'),
        ('Journal', 'BTC long proposal logged with thesis and bracket.', '19:53')]
expo = [('Equity index futures', 24), ('Government bond futures', 23), ('Currencies', 14), ('Energy', 10), ('Precious metals', 9), ('Digital assets', 6)]
corr_labels = ['EQ', 'RT', 'FX', 'EN', 'MT']
corr = [[1, -.35, .2, .45, .1], [-.35, 1, -.1, -.2, .25], [.2, -.1, 1, .05, -.3], [.45, -.2, .05, 1, .15], [.1, .25, -.3, .15, 1]]


def ccol(v):
    if v >= 0:
        return f'rgba(32,206,136,{0.08 + v * 0.55:.2f})'
    return f'rgba(224,133,122,{0.08 - v * 0.7:.2f})'


heat = ''.join(f'<i style="background: {ccol(corr[r][c])}">{corr[r][c]:+.2f}</i>'.replace('+1.00', '1.00') for r in range(5) for c in range(5))
app = f"""<div class="vp-app" aria-hidden="true">
<div class="vp-top">
<span class="vp-logo" data-hs="logo"><svg viewBox="0 0 16 14"><path d="M1 1 8 13 15 1" fill="none" stroke="#20CE88" stroke-width="2.2"/></svg>VECTOR</span>
<span class="vp-seg"><span>Futures</span><span class="on">Digital assets</span></span>
<nav class="vp-nav"><span data-v="today">Today</span><span data-v="trade" class="on">Trade</span><span data-v="agents" data-hs="agents">Agents</span><span data-v="news">News</span><span data-v="portfolio">Portfolio</span><span data-v="teamv">Team</span></nav>
<span class="vp-feed" data-hs="feed"><i></i>Feeds connected</span>
<span class="vp-search"><svg viewBox="0 0 14 14"><circle cx="6" cy="6" r="4.3" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="m9.3 9.3 3.2 3.2" stroke="currentColor" stroke-width="1.4"/></svg><kbd>⌘K</kbd></span>
<span class="vp-ask" data-hs="ask"><svg viewBox="0 0 14 14"><path d="M7 1.5 8.4 5.6 12.5 7 8.4 8.4 7 12.5 5.6 8.4 1.5 7 5.6 5.6Z" fill="currentColor"/></svg>Ask VECTOR</span>
<span class="vp-mode"><span>Simple</span><span class="on">Advanced</span></span>
<span class="vp-av">ID</span>
</div>
<div class="vp-strip"><span class="vp-acct">Digital desk</span><div class="vp-ticks" data-hs="ticker">{ticker}</div><span class="vp-views"><span>Desk</span><span class="on">Chart focus</span><span>Wire triage</span></span><span class="vp-lock" data-hs="lock"><svg viewBox="0 0 12 14"><path d="M3 6V4a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" stroke-width="1.3"/><rect x="1.5" y="6" width="9" height="7" rx="1.5" fill="currentColor"/></svg>Lock</span></div>
<div class="vp-body">
<div class="vp-main">
<div class="vp-pane vp-pane--chart on" data-pane="trade">
<div class="vp-chead"><b>BTC</b><span class="vp-tf"><span>1m</span><span>5m</span><span>15m</span><span>1h</span><span>4h</span><span class="on">1D</span></span><span class="vp-layers" data-hs="layers"><em>Layers</em><span data-l="news">News</span><span data-l="fills" class="on">Fills</span><span data-l="team">Team</span><span data-l="agents">Agents</span><span data-l="pos" class="on">Positions</span></span></div>
<div class="vp-ohlc">BTC <i class="up">O 47,305.0 &nbsp;H 51,039.0 &nbsp;L 46,810.0 &nbsp;C 49,784.0 &nbsp;+5.24%</i></div>
<div class="vp-cwrap">{chart}<div class="vp-tip" role="presentation"></div></div>
</div>
<div class="vp-pane vp-pane--port" data-pane="portfolio">
<div class="vp-ph"><b>Portfolio</b><span>Both desks · example book</span></div>
<div class="vp-pgrid">
<div class="vp-card"><div class="vp-ck">Exposure by asset class</div>{''.join(f'<div class="vp-ex"><span>{a}</span><i style="--w: {v * 3.4}%"></i><b>{v}%</b></div>' for a, v in expo)}<div class="vp-cfoot">Gross exposure 86% of a 150% cap</div></div>
<div class="vp-card"><div class="vp-ck">Risk budget</div>
<div class="vp-gg"><span>Daily loss limit in use</span><i style="--w: 38%"></i><b>38%</b></div>
<div class="vp-gg"><span>Drawdown room used</span><i style="--w: 21%"></i><b>21%</b></div>
<div class="vp-gg"><span>Correlated-theme cap used</span><i style="--w: 72%"></i><b>72%</b></div>
<div class="vp-gg"><span>Largest single position</span><i style="--w: 49%"></i><b>49%</b></div>
<div class="vp-cfoot">Measured against limits set before the trade</div></div>
<div class="vp-card vp-card--heat"><div class="vp-ck">Correlation, 60 days</div><div class="vp-heat"><span></span>{''.join(f'<span>{l}</span>' for l in corr_labels)}{''.join(f'<span>{corr_labels[r]}</span>' + ''.join(f'<i style="background: {ccol(corr[r][c])}">{"1.00" if r == c else f"{corr[r][c]:+.2f}"}</i>' for c in range(5)) for r in range(5))}</div><div class="vp-cfoot">Themes that move together share one cap</div></div>
</div>
</div>
<div class="vp-acc">
<div class="vp-atabs"><b>Account</b><span data-t="pos" class="on" data-hs="positions">Positions</span><span data-t="orders">Orders</span><span data-t="fills">Fills</span><span data-t="team">Team</span></div>
<div class="vp-at on" data-t="pos"><table><thead><tr><th>Desk</th><th>Instrument</th><th>Size</th><th>Value · %</th><th>Entry</th><th>Mark</th><th>Result</th><th>Lev</th><th>Stop</th><th>Target</th></tr></thead>
<tbody><tr><td><span class="vp-pill">Digital desk</span></td><td><b>STRK</b> <span class="vp-lots">7 lots</span></td><td class="up">1,200,461.9</td><td>$50,749.53 · <span class="vp-am">49.9%</span></td><td>0.03110</td><td>0.04228</td><td class="up">+1.41R</td><td>3x</td><td>0.02000</td><td>0.08917</td></tr></tbody></table></div>
<div class="vp-at" data-t="team">{''.join(f'<div class="vp-note"><b>{a}</b><span>{b}</span><em>{c}</em></div>' for a, b, c in team)}</div>
</div>
</div>
<aside class="vp-ticket" data-hs="ticket">
<div class="vp-th"><b>Ticket</b><span>BTC</span><em>49,783.5</em></div>
<div class="vp-side"><span class="vp-long">Long</span><span class="vp-short">Short</span></div>
<div class="vp-row"><span>Bracket</span><div class="vp-br"><span data-b="0">0.5% / 1%</span><span data-b="1">1% / 2%</span><span data-b="2">1.5% / 4.5%</span></div></div>
<div class="vp-row"><span>Leverage <b class="vp-levv">3x</b></span><div class="vp-slide"><i class="vp-fill"></i><i class="vp-knob"></i></div><small>Desk maximum 3x, whatever the venue allows</small></div>
<div class="vp-row"><span>Thesis</span><div class="vp-thesis" data-ph="One line, goes in the journal"></div></div>
<div class="vp-risk" data-hs="risk"><div class="vp-rh"><b>Risk preview</b><span>Refresh</span></div>
<div class="vp-rr"><span>Daily room</span><b>$15,014</b><i style="--w: 62%"></i></div>
<div class="vp-rr"><span>Drawdown room</span><b>$26,396</b><i style="--w: 79%"></i></div>
<div class="vp-rr vp-rr--flat"><span>Per-trade limit</span><b>$2,035</b></div>
<div class="vp-rr vp-rr--flat"><span>Max position</span><b>$50,883</b></div>
<ul class="vp-checks"><li>Per-trade limit</li><li>Position cap</li><li>Correlated themes</li><li>Liquidity</li></ul></div>
<div class="vp-sum"><div><span>Entry</span><b>49,785.5</b></div><div><span>Qty</span><b class="vp-qty">0.20086</b></div><div><span>Notional</span><b class="vp-not">$10,000</b></div><div><span>Risk at stop</span><b class="vp-ras">—</b></div></div>
<span class="vp-go">Review order</span>
</aside>
</div>
<div class="vp-foot"><span class="vp-fh"><i></i>12 feeds healthy</span><span class="vp-mine"><span class="on">Mine</span><span>Shared</span></span><span>WS 94 ms</span><span class="vp-clock">UTC <b data-tz="UTC">19:53:22</b> &nbsp; London <b data-tz="Europe/London">19:53:22</b></span></div>
<div class="vp-drawer"><div class="vp-dh"><b><svg viewBox="0 0 14 14"><path d="M7 1.5 8.4 5.6 12.5 7 8.4 8.4 7 12.5 5.6 8.4 1.5 7 5.6 5.6Z" fill="currentColor"/></svg>Ask VECTOR</b><span class="vp-x">×</span></div>
<div class="vp-q" data-text="What moved BTC this week, and what does it mean for the digital desk?"></div>
<div class="vp-a" data-text="{answer}"></div>
<div class="vp-src"><span>Funding rates</span><span>Open interest</span><span>Exchange flows</span><span>FOMC statement</span></div>
<div class="vp-disc">Research only. VECTOR informs the desk; it never sizes a position or places an order.</div></div>
<div class="vp-toast">{TICK}Order checked against four limits and logged to the journal</div>
<div class="vp-cursor"><svg viewBox="0 0 20 22"><path d="M2 2 2 18 6.4 14 9.4 20.5 12.2 19.2 9.3 12.9 15.4 12.9Z" fill="#FFFFFF" stroke="#0B1310" stroke-width="1.3" stroke-linejoin="round"/></svg><i></i></div>
</div>"""
HOTSPOTS = [
    ('ticker', 'Market strip', 'Prices across futures and digital assets in one strip. Choose a market and the chart, ticket and research all follow it.'),
    ('layers', 'Chart layers', 'News, fills, team notes and agent ideas drawn on the price itself, so every decision can be read in its context.'),
    ('ask', 'Ask VECTOR', 'A research question in plain language, answered with sources and timestamps. It informs the desk; it never places an order.'),
    ('agents', 'Agents', 'AI research assistants that watch the markets around the clock and bring ideas forward for the desk to review.'),
    ('ticket', 'Order ticket', 'Every order starts with a bracket: the exit for profit and the stop for loss are set before entry, with a one-line thesis for the journal.'),
    ('risk', 'Risk preview', 'Before anything is sent, VECTOR shows the room left today, the drawdown room and each limit the order must pass.'),
    ('positions', 'Positions', 'Open positions with their stop, their target and their result in R: the multiple of the risk that was taken.'),
    ('lock', 'Lock', 'The emergency stop. One action halts the desk instantly.'),
    ('feed', 'Feed health', 'Every data feed is monitored. If one fails, the desk sees it here before it can affect a decision.'),
]
CHAPTERS = [
    ('Read the market', 'The desk opens the BTC chart and switches on the news layer. Each event sits on the price at the moment it happened.'),
    ('Ask VECTOR', 'A plain-language question gets a sourced, timestamped answer. Research only: the decision stays with the desk.'),
    ('Build the order', 'A bracket and a thesis come first. Leverage stays inside the desk limit, and the order passes four risk checks before review.'),
    ('Check the portfolio', 'Exposure, the risk budget and correlations across both desks, measured against limits set before the trade.'),
    ('Work as a team', 'Research, risk and the desk share one record. Every view and every order is logged with its reasoning.'),
]
hs_json = '[' + ','.join('{' + f'"id":"{a}","t":"{b}","d":"{c}"' + '}' for a, b, c in HOTSPOTS) + ']'
platform = f"""<section id="platform" class="vx-sec" style="background: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('The platform')}{h2('Inside VECTOR')}<p class="vx-p">This is the trading floor. Watch the guided tour, or switch to explore and select any highlighted point to see what it does.</p></div>
<div class="tour tour--vp vx-reveal" data-tour="vp" data-hs='{hs_json}'>
<div class="tour-bar"><div class="tour-modes" role="group" aria-label="Viewing mode"><button type="button" data-mode="tour" aria-pressed="true">Guided tour</button><button type="button" data-mode="explore" aria-pressed="false">Explore</button></div><button type="button" class="tour-play" aria-label="Pause the tour"><span></span></button></div>
<div class="tour-stage"><div class="tour-scale">{app}</div><div class="tour-hs"></div><div class="tour-pop" role="dialog" aria-live="polite" hidden><b></b><p></p><button type="button" aria-label="Close">×</button></div></div>
<ol class="tour-ch">{''.join(f'<li><button type="button" data-ch="{i}"><span class="tour-n">{i + 1}</span>{a}<i></i></button></li>' for i, (a, _) in enumerate(CHAPTERS))}</ol>
<p class="tour-cap" aria-live="polite" data-caps='{"|".join(b for _, b in CHAPTERS)}'>{CHAPTERS[0][1]}</p>
</div>
<p class="vx-note">An illustrative recreation of the VECTOR interface. Prices, positions and team notes are examples.</p>
<div class="vx-mods">
<div class="vx-mod vx-reveal"><div class="vx-mk">Market intelligence</div><ul><li>Prices, news, options positioning, economic calendars and key levels in one timestamped view</li><li>AI-assisted research brings forward ideas and sums up events as they happen</li><li>The desk decides on the same evidence, at the same moment</li></ul></div>
<div class="vx-mod vx-reveal" style="--d: 120ms"><div class="vx-mk">Risk discipline</div><ul><li>Limits are set before every decision and enforced automatically</li><li>Every order carries its stop, its target and its thesis before it is reviewed</li><li>AI tools inform research but never size a position or place an order</li></ul></div>
<div class="vx-mod vx-reveal" style="--d: 240ms"><div class="vx-mk">Record and oversight</div><ul><li>Every decision is logged with its reasoning</li><li>Positions and cash are reconciled daily against the broker’s own statements</li><li>New strategies are tested against years of market history before they are used</li></ul></div>
</div>
</div>
</section>"""

# ================================================================= risk: the rules, then the comparative stress test
groups = [
    ('Before the trade', ['Every position is sized to its volatility, inside fixed per-trade and portfolio limits', 'Exposure is capped by market, by asset class and by correlated themes', 'We trade only the most liquid contracts, so any position can be exited cleanly']),
    ('During the trade', ['Daily loss limits and drawdown circuit breakers cut risk automatically', 'An emergency stop can halt the desk instantly', 'Stress tests are run against historical crises and sudden market gaps']),
    ('After the trade', ['Positions and cash are reconciled every day against the broker, and a second person reviews any mismatch', 'A full audit trail records what was decided, by whom and why']),
    ('Governance', ['Duties are separated: the person who trades cannot move cash, and oversight is independent of trading', 'AI tools inform research but never size a position or place an order', 'Every strategy passes a validation period before it gets capital', 'Assets are held with a tier-one, regulated broker on centrally cleared exchanges']),
]
k = 0
rg_parts = []
for gi, (t, xs) in enumerate(groups):
    lis = []
    for x in xs:
        lis.append(f'<li style="--i: {k}"><span class="rk-tick">{TICK}</span><span class="rk-t">{x}</span></li>')
        k += 1
    rg_parts.append(f'<div class="rk-g"><h3>{t}</h3><ul>{"".join(lis)}</ul></div>')
SCEN = [('gfc', 'Financial crisis, 2008'), ('covid', 'Pandemic shock, 2020'), ('rates', 'Rate shock, 2022'), ('gap', 'Overnight oil gap')]
COMP = [('static', 'Static allocation'), ('stops', 'Fixed stop-losses'), ('voltgt', 'Volatility targeting')]
risk = f"""<section id="risk" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Risk', True)}{h2('How we manage risk', True)}<p class="vx-p vx-p--dark">Risk is decided before the trade, enforced during it and checked after it. Each rule below runs on every order, on both desks.</p></div>
<div class="rk-grid" id="rk">{''.join(rg_parts)}</div>
<div class="st" id="stress">
<div class="st-top"><div class="st-k">Stress test</div><h3>VECTOR against common approaches</h3><p>Choose a crisis and an approach widely used elsewhere, then adjust the settings. The model runs the same example futures portfolio through ten trading days under both, and measures the results.</p></div>
<div class="st-body">
<div class="st-ctl">
<div class="st-lbl">Scenario</div><div class="st-scen" role="group" aria-label="Scenario">{''.join(f'<button type="button" data-s="{a}" aria-pressed="{"true" if i == 0 else "false"}">{b}</button>' for i, (a, b) in enumerate(SCEN))}</div>
<div class="st-lbl">Compare with</div><div class="st-comp" role="group" aria-label="Approach to compare">{''.join(f'<button type="button" data-c="{a}" aria-pressed="{"true" if i == 1 else "false"}">{b}</button>' for i, (a, b) in enumerate(COMP))}</div>
<p class="st-cdesc" id="st-cdesc"></p>
<label class="st-lbl" for="st-gross">Gross exposure <output id="st-gross-o">100%</output></label><input id="st-gross" type="range" min="50" max="200" step="10" value="100">
<label class="st-lbl" for="st-limit">VECTOR daily loss limit <output id="st-limit-o">2.0%</output></label><input id="st-limit" type="range" min="1" max="4" step="0.5" value="2">
<div class="st-book"><div class="st-lbl">Example portfolio, after VECTOR’s sizing</div><ul id="st-book"></ul></div>
</div>
<div class="st-out">
<div class="st-legend"><span class="v">VECTOR</span><span class="c" id="st-cname">Fixed stop-losses</span></div>
<svg class="st-chart" id="st-chart" viewBox="0 0 560 250" role="img" aria-label="Portfolio value over ten trading days under both approaches"></svg>
<table class="st-tab"><thead><tr><th></th><th>VECTOR</th><th id="st-cth">Fixed stop-losses</th></tr></thead><tbody id="st-tab"></tbody></table>
<ul class="st-flags" id="st-flags"></ul>
<p class="st-explain" id="st-explain"></p>
</div>
</div>
<details class="st-method"><summary>How the model works</summary><p>The example book holds equity index, government bond, US dollar, energy and gold futures. Each scenario is ten trading days of moves stylised from the named event. Volatility is estimated each day from recent moves, so every approach only knows what has already happened. VECTOR sizes each position so no single market dominates the risk, caps correlated themes at 40% of gross exposure, scales the book to its volatility, de-risks by half when the daily loss limit is reached, and closes the book if the drawdown reaches three times that limit. Stop-losses close each position after an 8% adverse move; an overnight gap fills beyond the stop. Volatility targeting scales the whole book to a fixed volatility, with no limits on individual positions.</p></details>
<p class="vx-note vx-note--dark">Illustrative model only. Scenario moves are stylised from past market events and the portfolio is an example. Results are not forecasts, back-tested performance or a guarantee that losses will be limited.</p>
</div>
</div>
</section>"""

# ================================================================= I'ECO Capital: the house and its routes
cap_points = [
    ('Strategy', 'Global macro futures at the core, traded through the deepest, centrally cleared markets. A systematic, rules-based research track runs alongside the discretionary desk.'),
    ('Track record first', 'Proprietary trading on I\'ECO’s own capital comes first. It starts the track record, held at a third-party broker, before outside capital is accepted.'),
    ('Regulated structure', 'The investment vehicle will be set up with an established, regulated fund platform acting as the fund’s manager, so investors benefit from an independent layer of regulatory oversight from launch.'),
    ('Independent oversight', 'An independent administrator calculates the net asset value, an independent auditor signs off the accounts, and assets are held with a tier-one, regulated broker.'),
    ('Founding terms', 'Seed partners come in on founding terms: preferential economics in recognition of an early commitment. Final terms are set out in the fund’s offering documents.'),
    ('Room to grow', 'Over time, a standalone fund for institutional allocators, with more markets and strategies added. The non-traditional desk only receives separate capital once proven.'),
]
# stations: (route, label, description)
ROUTES = {
    'macro': ('Global macro', '#0F6B45', False, ['Equity indices', 'Interest rates', 'Currencies', 'Energy', 'Precious metals']),
    'sys': ('Systematic research', '#20CE88', False, ['Rules-based strategies', 'New markets, as proven']),
    'dig': ('Digital and event markets', '#7FA88C', True, ['Crypto perpetual futures', 'Prediction markets']),
}
DESC = {
    'Equity indices': 'Futures on the world’s major equity indices.',
    'Interest rates': 'Government bond and rate futures.',
    'Currencies': 'Currency futures on the most liquid pairs.',
    'Energy': 'Crude oil and energy futures.',
    'Precious metals': 'Gold and silver futures.',
    'Rules-based strategies': 'A systematic research track that runs alongside the discretionary desk.',
    'New markets, as proven': 'Markets and strategies are added only after each passes its validation period.',
    'Crypto perpetual futures': 'Research-led trading in digital assets, on separate capital once proven.',
    'Prediction markets': 'Event markets, researched and tracked on their own record.',
}


def house_svg(vertical=False):
    """The fund as a house: four independent parties as its columns, investors' capital as its base,
    and metro-style routes out to each market it trades. Returns flow back along every route."""
    W, H = (420, 1000) if vertical else (1200, 750)
    hx = W / 2
    hw = 300 if vertical else 380
    L, R = hx - hw / 2, hx + hw / 2
    roof_t, roof_b = 26, 116
    col_t, col_b = roof_b + 26, roof_b + 166
    base_b = col_b + 36
    out = [f'<svg class="vh-svg{" vh-svg--v" if vertical else ""}" viewBox="0 0 {W} {H}" fill="none" role="img" aria-label="I\'ECO Capital drawn as a house held up by four independent parties, with routes out to each market it trades">']
    routes, stations, names = [], [], []
    if vertical:
        cx3 = [78, hx, W - 78]
        for j, key in enumerate(['macro', 'sys', 'dig']):
            name, col, dashed, sts = ROUTES[key]
            x, sx = cx3[j], hx + (j - 1) * 70
            d = f'M{sx} {base_b} V{base_b + 30}' + (f' Q{sx} {base_b + 60} {x + (40 if j == 0 else -40)} {base_b + 60} H{x + (-0 if j == 1 else 0)}' if j != 1 else '')
            if j == 0:
                d = f'M{sx} {base_b} V{base_b + 24} Q{sx} {base_b + 54} {sx - 30} {base_b + 54} H{x + 30} Q{x} {base_b + 54} {x} {base_b + 84}'
            elif j == 2:
                d = f'M{sx} {base_b} V{base_b + 24} Q{sx} {base_b + 54} {sx + 30} {base_b + 54} H{x - 30} Q{x} {base_b + 54} {x} {base_b + 84}'
            ys = [base_b + 130 + i * 118 for i in range(len(sts))]
            d += f' V{ys[-1]}'
            routes.append((key, d, col, dashed))
            names.append((x, base_b + 108, name.split(' ')[0] if key != 'dig' else 'Digital', col, 'middle'))
            for i, lab in enumerate(sts):
                stations.append((key, x, ys[i], lab, col, 'below'))
    else:
        top = base_b + 70
        mx, dx = 210, W - 230
        dm = f'M{hx - 90} {base_b} V{top - 30} Q{hx - 90} {top} {hx - 120} {top} H{mx + 30} Q{mx} {top} {mx} {top + 30} V{top + 322}'
        ds = f'M{hx} {base_b} V{top + 224}'
        dd = f'M{hx + 90} {base_b} V{top - 30} Q{hx + 90} {top} {hx + 120} {top} H{dx - 30} Q{dx} {top} {dx} {top + 30} V{top + 184}'
        routes += [('macro', dm, ROUTES['macro'][1], False), ('sys', ds, ROUTES['sys'][1], False), ('dig', dd, ROUTES['dig'][1], True)]
        names += [((hx - 120 + mx) / 2, top - 14, 'Global macro', ROUTES['macro'][1], 'middle'), (hx - 16, top + 34, 'Systematic research', ROUTES['sys'][1], 'end'), ((hx + 120 + dx) / 2 + 20, top + 28, 'Digital and event markets · once proven', '#5E8A6D', 'middle')]
        for i, lab in enumerate(ROUTES['macro'][3]):
            stations.append(('macro', mx, top + 74 + i * 62, lab, ROUTES['macro'][1], 'right'))
        for i, lab in enumerate(ROUTES['sys'][3]):
            stations.append(('sys', hx, top + 104 + i * 120, lab, ROUTES['sys'][1], 'right'))
        for i, lab in enumerate(ROUTES['dig'][3]):
            stations.append(('dig', dx, top + 74 + i * 110, lab, ROUTES['dig'][1], 'right'))
    out.append('<g class="vh-routes">')
    for key, d, col, dashed in routes:
        out.append(f'<path class="vh-rt{" vh-rt--d" if dashed else ""}" d="{d}" stroke="{col}" stroke-width="{4 if dashed else 5}" stroke-linecap="round" stroke-linejoin="round"{" stroke-dasharray=\"1 11\"" if dashed else " pathLength=\"1000\""}/>')
    out.append('</g><g class="vh-flowdots">')
    for k, (key, d, col, dashed) in enumerate(routes):
        for n in range(2):
            out.append(f'<circle r="5" fill="{col}" stroke="#FFFFFF" stroke-width="2"><animateMotion dur="{6 + k}s" begin="{-n * 3 - k}s" repeatCount="indefinite" keyPoints="1;0" keyTimes="0;1" calcMode="linear" path="{d}"/></circle>')
    out.append('</g><g class="vh-names">')
    for x, y, n, col, anc in names:
        out.append(f'<text class="vh-ln" x="{x}" y="{y}" text-anchor="{anc}" fill="{col}">{n}</text>')
    out.append('</g><g class="vh-st">')
    for key, x, y, lab, col, side in stations:
        if side == 'below':
            words = lab.split(' ')
            mid = (len(words) + 1) // 2
            l1, l2 = ' '.join(words[:mid]), ' '.join(words[mid:])
            label = f'<text x="{x}" y="{y + 32}" text-anchor="middle">{l1}</text>' + (f'<text x="{x}" y="{y + 50}" text-anchor="middle">{l2}</text>' if l2 else '')
        else:
            label = f'<text x="{x + 22}" y="{y + 5}">{lab}</text>'
        out.append(f'<g class="vh-s" tabindex="0" role="button" aria-label="{lab}" data-tip="{DESC[lab]}"><circle class="vh-sc" cx="{x}" cy="{y}" r="10" fill="#FFFFFF" stroke="{col}" stroke-width="4"/>{label}</g>')
    out.append('</g>')
    # the house
    cols = ['Regulated platform', 'Administrator', 'Auditor', 'Tier-one broker']
    span = hw - 70
    cxs = [L + 35 + span * (i + 0.5) / 4 for i in range(4)]
    out.append('<g class="vh-house">')
    out.append(f'<path class="vh-glow" d="M{L - 16} {roof_b} L{hx} {roof_t - 14} L{R + 16} {roof_b} Z"/>')
    out.append(f'<path d="M{L - 16} {roof_b} L{hx} {roof_t - 14} L{R + 16} {roof_b} Z" fill="#001501"/>')
    out.append(f'<path d="M{L + 30} {roof_b - 8} L{hx} {roof_t + 12} L{R - 30} {roof_b - 8}" stroke="#20CE88" stroke-opacity=".35"/>')
    out.append(f'<text class="vh-name" x="{hx}" y="{roof_b - 22}" text-anchor="middle">I\'ECO Capital</text>')
    out.append(f'<rect x="{L - 8}" y="{roof_b}" width="{hw + 16}" height="18" fill="#0F6B45"/><text class="vh-arch" x="{hx}" y="{roof_b + 13}" text-anchor="middle">TRADED ON VECTOR</text>')
    out.append(f'<rect x="{L + 4}" y="{roof_b + 18}" width="{hw - 8}" height="6" fill="#001501"/>')
    for i, c in enumerate(cxs):
        out.append(f'<rect x="{c - 15}" y="{col_t}" width="30" height="{col_b - col_t}" fill="#FFFFFF" stroke="#C9D3CA"/><rect x="{c - 20}" y="{col_t - 6}" width="40" height="6" fill="#9DB3A3"/><rect x="{c - 20}" y="{col_b - 6}" width="40" height="6" fill="#9DB3A3"/>')
        mid = (col_t + col_b) / 2
        out.append(f'<text class="vh-cl" x="{c}" y="{mid + 4}" text-anchor="middle" transform="rotate(-90 {c} {mid})">{cols[i]}</text>')
    door = (cxs[1] + cxs[2]) / 2
    out.append(f'<path class="vh-door" d="M{door - 24} {col_b} V{col_b - 62} A24 24 0 0 1 {door + 24} {col_b - 62} V{col_b} Z"/>')
    out.append(f'<text class="vh-door-t" x="{door}" y="{col_b - 30}" text-anchor="middle">Client</text><text class="vh-door-t" x="{door}" y="{col_b - 17}" text-anchor="middle">portal</text>')
    out.append(f'<rect x="{L - 20}" y="{col_b}" width="{hw + 40}" height="12" fill="#001501"/><rect x="{L - 36}" y="{col_b + 12}" width="{hw + 72}" height="24" fill="#0F6B45"/>')
    out.append(f'<text class="vh-arch" x="{hx}" y="{col_b + 28}" text-anchor="middle">INVESTORS’ CAPITAL</text>')
    out.append('</g></svg>')
    return ''.join(out)


capital = f"""<section id="capital" class="vx-sec" style="background: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('I\'ECO Capital')}{h2('The fund that trades on VECTOR')}
<p class="vx-p">I\'ECO Capital is I\'ECO’s own investment fund, managed on VECTOR. It brings together the platform’s intelligence, its risk discipline and its independent record in a single, investable strategy.</p></div>
<figure class="vh vx-reveal">
<div class="vh-frame">{house_svg(False)}{house_svg(True)}<div class="vh-tip" hidden></div></div>
<figcaption class="vh-cap"><p>One house for every source of return. The fund stands on its investors’ capital and is held up by four independent parties: a regulated platform, an administrator for the net asset value, an auditor for the accounts and a tier-one broker for custody. Its routes reach out to each market it trades, and everything earned along them returns to the same house, where investors see it through the client portal.</p>
<ul class="vh-key"><li><i class="s"></i>Core routes of the fund</li><li><i class="d"></i>Added only once proven</li><li><i class="p"></i>Returns flowing back to the fund</li></ul></figcaption>
</figure>
<p class="vx-note">Select a station to read about it.</p>
<p class="vx-p vh-p vx-reveal">It is built the way institutional investors expect a fund to be built: independent valuation, independent audit, segregated custody and regular reporting, with every decision traceable from evidence to outcome.</p>
<ul class="cap-grid">{''.join(f'<li class="vx-reveal" style="--d: {(i % 3) * 100}ms"><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(cap_points))}</ul>
</div>
</section>"""

# ================================================================= the client portal: guided tour
STAGES = [('Profile and documents', 'done', '12 Nov'), ('I\'ECO review', 'done', '26 Nov'), ('Investor matching', 'now', 'Now'), ('Indicative terms', '', 'Jan'), ('Closing', '', '')]
pt_app = f"""<div class="pt-app" aria-hidden="true">
<div class="pt-bar"><i></i><i></i><i></i><span>portal.iecoholdings.com</span></div>
<div class="pt-in">
<aside class="pt-side"><div class="pt-logo">I\'ECO<small>Client portal</small></div>
<span class="pt-nav on" data-v="overview">Overview</span><span class="pt-nav" data-v="deals">Deals</span><span class="pt-nav" data-v="wealth">Wealth</span><span class="pt-nav" data-v="docs">Documents</span><span class="pt-nav" data-v="msgs">Messages</span>
<div class="pt-rm" data-v="msgs"><span>Your relationship manager</span><b>Relationship manager</b><em>One message away</em></div></aside>
<div class="pt-main">
<div class="pt-view on" data-v="overview">
<div class="pt-hi"><small>Example Bank plc · Strictly confidential</small>Good afternoon. Here is where everything stands.</div>
<div class="pt-kpis"><div><span>Mandate</span><b>Investor matching</b><em>Stage 3 of 5</em></div><div><span>Capital with I\'ECO Capital</span><b>$12.48M</b><em>Valued by the administrator</em></div><div><span>Next statement</span><b>31 Dec</b><em>Monthly NAV statement</em></div></div>
<div class="pt-wait"><div class="pt-k">Waiting on you <em>2 items</em></div><div class="pt-item"><b>Confirm ownership structure</b><span>Pre-filled from the public register</span><i>Review</i></div><div class="pt-item"><b>Audited financial statements</b><span>Latest two financial years</span><i>Upload</i></div></div>
</div>
<div class="pt-view" data-v="deals">
<div class="pt-hi"><small>Deals</small>How each mandate is coming along</div>
<div class="pt-deal on"><div class="pt-dt"><b>Senior debt facility</b><span>USD 30m · 3 to 5 years</span><em class="pt-st">In progress</em></div>
<ol class="pt-steps">{''.join(f'<li class="{c}"><span></span><b>{a}</b><em>{d}</em></li>' for a, c, d in STAGES)}</ol>
<div class="pt-feed"><div><em>8 Dec</em>Three lenders reviewing the information memorandum</div><div><em>2 Dec</em>Profile approved by the I\'ECO review team</div><div><em>26 Nov</em>Documents verified</div></div></div>
<div class="pt-deal"><div class="pt-dt"><b>Trade finance line</b><span>USD 10m · 1 year</span><em class="pt-st pt-st--done">Completed</em></div></div>
</div>
<div class="pt-view" data-v="wealth">
<div class="pt-hi"><small>Wealth</small>Your capital with I\'ECO Capital</div>
<div class="pt-wgrid"><div class="pt-card"><div class="pt-k">Net asset value <em>12 months</em></div><svg viewBox="0 0 400 130" preserveAspectRatio="none"><defs><linearGradient id="ptg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#20CE88" stop-opacity=".28"/><stop offset="1" stop-color="#20CE88" stop-opacity="0"/></linearGradient></defs><path d="M0 104 L36 98 L72 100 L108 88 L144 92 L180 78 L216 80 L252 66 L288 70 L324 54 L360 48 L400 38 L400 130 L0 130 Z" fill="url(#ptg)"/><path class="pt-line" d="M0 104 L36 98 L72 100 L108 88 L144 92 L180 78 L216 80 L252 66 L288 70 L324 54 L360 48 L400 38" stroke="#0F6B45" stroke-width="2.2" fill="none" pathLength="1"/></svg><div class="pt-wv"><b>$12.48M</b><span>Valued by the independent administrator, 30 Nov</span></div></div>
<div class="pt-card"><div class="pt-k">Allocation</div>{''.join(f'<div class="pt-al"><span>{a}</span><i style="--w: {v * 2.4}%; background: {c}"></i><b>{v}%</b></div>' for a, v, c in [('Equity index futures', 34, '#001501'), ('Interest rates', 24, '#0F6B45'), ('Currencies', 18, '#20CE88'), ('Commodities', 14, '#9DB3A3'), ('Cash at custodian', 10, '#C9D1C9')])}<div class="pt-mm"><span>Margin in use <b>14%</b></span><span>Cash at custodian <b>$1.25M</b></span></div></div></div>
</div>
<div class="pt-view" data-v="docs">
<div class="pt-hi"><small>Documents</small>Every statement, letter and agreement</div>
<div class="pt-dgrid"><ul class="pt-docs"><li class="pt-d1"><span>Monthly NAV statement</span><em>November 2026</em><b>PDF</b></li><li><span>Quarterly investor letter</span><em>Q3 2026</em><b>PDF</b></li><li><span>Risk review</span><em>Q3 2026</em><b>PDF</b></li><li><span>Audited financial statements</span><em>Year ended 2025</em><b>PDF</b></li><li><span>Information memorandum</span><em>Senior debt facility</em><b>PDF</b></li></ul>
<div class="pt-pdf"><div class="pt-ph"><b>I\'ECO Capital</b><span>Monthly NAV statement · November 2026</span></div><div class="pt-pl"><span>Opening value</span><b>$12,301,220</b></div><div class="pt-pl"><span>Subscriptions</span><b>$0</b></div><div class="pt-pl"><span>Change in value</span><b>$178,640</b></div><div class="pt-pl pt-pl--t"><span>Closing value</span><b>$12,479,860</b></div><i></i><i></i><i class="s"></i><div class="pt-pf">Calculated by the independent administrator</div></div></div>
</div>
<div class="pt-view" data-v="msgs">
<div class="pt-hi"><small>Messages</small>Your relationship manager</div>
<div class="pt-thread"><div class="pt-msg"><b>I\'ECO</b><p>Your November NAV statement is ready in Documents. Three lenders are now reviewing the information memorandum for the senior facility; we expect first feedback next week.</p><em>Today, 14:12</em></div>
<div class="pt-msg pt-msg--me"><b>You</b><p class="pt-type" data-text="Thank you. Could we set a call for Thursday to go through the lender feedback?"></p><em>Today, 14:20</em></div></div>
</div>
</div>
</div>
<div class="vp-cursor"><svg viewBox="0 0 20 22"><path d="M2 2 2 18 6.4 14 9.4 20.5 12.2 19.2 9.3 12.9 15.4 12.9Z" fill="#FFFFFF" stroke="#0B1310" stroke-width="1.3" stroke-linejoin="round"/></svg><i></i></div>
</div>"""
PT_CH = [
    ('Overview', 'Where everything stands today: the mandate stage, capital with I\'ECO Capital, the next statement and anything waiting on the client.'),
    ('Deals', 'Each mandate, stage by stage, with every step dated: what is done, what is happening now and what comes next.'),
    ('Wealth', 'For clients invested with I\'ECO Capital: net asset value over time, allocation, cash at the custodian and margin in use.'),
    ('Documents', 'Statements, investor letters, risk reviews, audited accounts and deal documents, opened in one secure library.'),
    ('Messages', 'A named relationship manager, one message away, with the whole conversation kept beside the work.'),
]
FEAT = [
    ('Deals', 'Every mandate followed step by step, from profile and documents through review and investor matching to terms and closing, with what we need from you clearly marked.', '<path d="M3 6h12M3 12h8M3 18h5" /><circle cx="19" cy="18" r="2.4"/>'),
    ('Wealth', 'For clients invested with I\'ECO Capital: the net asset value, how the capital is allocated, cash at the custodian and margin in use, valued independently.', '<path d="M3 19 9 12l4 4 8-9"/><path d="M16 7h5v5"/>'),
    ('Documents', 'Every statement, investor letter, risk review, audited account and deal document, kept in one secure library.', '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>'),
    ('Your team at I\'ECO', 'A named relationship manager, one message away, with the whole conversation kept beside the work.', '<path d="M4 5h16v11H8l-4 4z"/>'),
]
months = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D']
cal = ''.join(f'<div class="rc-m"><span>{m}</span><i class="m"></i>{"<i class=\"q\"></i>" if (i + 1) % 3 == 0 else ""}{"<i class=\"a\"></i>" if i == 11 else ""}</div>' for i, m in enumerate(months))
reporting = f"""<section id="reporting" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Investor reporting', True)}{h2('The client portal', True)}<p class="vx-p vx-p--dark">The portal is where clients find everything they need: how each deal is progressing, how their capital is managed if they invest with us, and every statement and document, prepared independently and on a regular schedule.</p></div>
<div class="pt-wrap">
<div class="tour tour--pt vx-reveal" data-tour="pt">
<div class="tour-bar"><span class="tour-title">Guided tour</span><button type="button" class="tour-play" aria-label="Pause the tour"><span></span></button></div>
<div class="tour-stage"><div class="tour-scale">{pt_app}</div></div>
<ol class="tour-ch">{''.join(f'<li><button type="button" data-ch="{i}"><span class="tour-n">{i + 1}</span>{a}<i></i></button></li>' for i, (a, _) in enumerate(PT_CH))}</ol>
<p class="tour-cap" aria-live="polite" data-caps='{"|".join(b for _, b in PT_CH)}'>{PT_CH[0][1]}</p>
</div>
<ul class="pt-feat vx-reveal" style="--d: 120ms">{''.join(f'<li data-f="{i + 1}"><svg viewBox="0 0 24 24" aria-hidden="true">{ic}</svg><div><b>{a}</b><p>{b}</p></div></li>' for i, (a, b, ic) in enumerate(FEAT))}</ul>
</div>
<div class="rc vx-reveal">
<div class="rc-txt"><h3>A year of reporting</h3><p>Investors don’t need a live screen to trust their capital. They need independent, regular and clear reporting, and one place to find it.</p>
<ul class="rc-key"><li><i class="m"></i><span><b>Monthly</b> Performance and NAV statement, calculated by an independent administrator</span></li><li><i class="q"></i><span><b>Quarterly</b> Investor letter with performance attribution, risk review and market outlook</span></li><li><i class="a"></i><span><b>Annually</b> Audited financial statements</span></li><li><i class="p"></i><span><b>Always</b> A secure investor portal holding every statement and document</span></li></ul></div>
<div class="rc-cal" aria-hidden="true"><div class="rc-row">{cal}</div><div class="rc-always"><span>Client portal, always available</span></div></div>
</div>
<p class="vx-note vx-note--dark">The portal tour is an illustrative recreation with example names and figures.</p>
</div>
</section>"""

# ================================================================= seed partners (unchanged)
seed_start = s.index('<section id="seed"')
seed = s[seed_start:s.index('</section>', seed_start) + len('</section>')]

a = s.index('<section id="top"')
b = s.index('<section id="connect"')
s = s[:a] + '\n\n'.join([hero, about, desks, platform, risk, capital, reporting, seed]) + '\n\n' + s[b:]
s = re.sub(r'<title>[^<]*</title>', '<title>I\'ECO Holdings | VECTOR</title>', s, count=1)
if 'assets/vector.js' not in s:
    s = s.replace('<script src="assets/contact.js" defer></script>', '<script src="assets/contact.js" defer></script>\n<script src="assets/vector.js" defer></script>')
open(PATH, 'w', encoding='utf-8').write(s)
print('VECTOR page built')
