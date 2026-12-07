"""VECTOR page (7 Dec 2026): replaces the Money management page body.
Structure: hero → what VECTOR is → two desks → the platform → risk (with a stress test) → I'ECO Capital
→ investor reporting and the client portal → the seed-partner pitch → contact.
Every statement carried over from the previous page is kept; the roadmap is removed and its completed facts
are folded into the product copy. Mock interfaces are illustrative and labelled as such.
Usage: python3 tools/build_vector.py money-management.html"""
import re, sys
PATH = sys.argv[1]
s = open(PATH, encoding='utf-8').read()

SERIF = "font-family: 'Cormorant Garamond', Georgia, serif"
def eb(text, dark=False):
    c = '#20CE88' if dark else '#0F6B45'
    return f'<div class="vx-eb" style="color: {c}"><span style="background: {c}"></span>{text}</div>'
def h2(text, dark=False):
    return f'<h2 class="vx-h2" style="color: {"#FFFFFF" if dark else "#001501"}">{text}</h2>'
ARROW = '<svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M3 7h8M7.5 3.5 11 7l-3.5 3.5" stroke="currentColor" stroke-width="1.4"/></svg>'

# ---------------------------------------------------------------- hero
hero = f"""<section id="top" class="hero vx-hero" style="background: #001501; color: #FFFFFF; position: relative; overflow: hidden">
<div class="vx-grid-bg" aria-hidden="true"></div>
<svg class="vx-hero-vec" viewBox="0 0 600 600" fill="none" aria-hidden="true"><circle cx="120" cy="480" r="5" fill="#20CE88"/><path class="vx-hv-line" d="M120 480 L470 150" stroke="#20CE88" stroke-width="1.5"/><path class="vx-hv-head" d="M470 150 l-26 6 m26 -6 l-7 25" stroke="#20CE88" stroke-width="1.5"/><path d="M120 480 H520 M120 480 V80" stroke="rgba(255,255,255,.16)" stroke-width="1"/><path class="vx-hv-arc" d="M210 480 A90 90 0 0 0 185 418" stroke="rgba(32,206,136,.6)" stroke-width="1"/></svg>
<div class="vx-hero-in">
<div class="vx-rise" style="--d: 0ms">{eb('VECTOR · I’ECO markets', True)}</div>
<h1 class="vx-h1 vx-rise" style="--d: 80ms">VECTOR</h1>
<div class="vx-tag vx-rise" style="--d: 160ms">Intelligence. Discipline. Evidence.</div>
<p class="vx-lead vx-rise" style="--d: 240ms">VECTOR is I’ECO’s markets platform: market intelligence, risk control and a complete record of every trading decision, all in one place. We are developing it into quantum-resistant intelligence software for investment managers and hedge funds.</p>
<div class="vx-cta vx-rise" style="--d: 320ms"><a class="vx-btn vx-btn--light" href="#seed">Become a seed partner</a><a class="vx-btn vx-btn--line" href="#platform">Explore the platform</a></div>
<ol class="vx-three vx-rise" style="--d: 420ms">
<li><a href="#platform"><span class="n">01</span><b>VECTOR</b><span>The platform software</span></a></li>
<li><a href="#capital"><span class="n">02</span><b>I’ECO Capital</b><span>The investment fund</span></a></li>
<li><a href="#reporting"><span class="n">03</span><b>Client portal</b><span>Your capital, in view</span></a></li>
</ol>
</div>
</section>"""

# ---------------------------------------------------------------- what VECTOR is
pillars = [
    ('Direction', 'Every view rests on evidence.', 'Each idea starts from economic conditions, central bank policy, and market positioning and flows, brought together in one timestamped view, so the desk decides on the same evidence at the same moment.'),
    ('Magnitude', 'Every position is sized by rules.', 'Size is set by volatility, inside fixed per-trade and portfolio limits, before any order is placed. Judgement chooses the direction; the rules decide how much.'),
    ('Record', 'Every outcome is recorded.', 'Every decision is logged with its reasoning and reconciled daily against the broker’s own statements, building a track record that can be verified independently.'),
]
about = f"""<section id="about" class="vx-sec" style="background: #FFFFFF">
<div class="vx-in">
<div class="vx-split">
<div class="vx-col vx-reveal">{eb('What we are')}{h2('Market intelligence, built to last')}
<p class="vx-p">I’ECO works with commercial banks and development finance institutions around the world. That means reading currencies, rates, commodities and policy every day. VECTOR turns that understanding into a structured trading operation.</p>
<p class="vx-p">We are now developing VECTOR into intelligence software for investment managers and hedge funds: one secure environment where research, risk and records live together. It is designed around the post-quantum encryption standards published by NIST in 2024, so confidential strategies, positions and client data stay protected as computing power advances.</p>
<p class="vx-p">VECTOR already runs on dedicated London infrastructure, with an institutional brokerage account in place and the futures desk operating with its decision log, risk limits and reconciliation.</p>
</div>
<figure class="vx-vec vx-reveal" aria-label="A vector has a direction and a magnitude">
<svg viewBox="0 0 420 360" fill="none" aria-hidden="true">
<path d="M40 320 H400 M40 320 V20" stroke="#D9DED8"/>
<g stroke="#ECEFEB">{''.join(f'<path d="M{40 + i * 60} 320 V20"/>' for i in range(1, 7))}{''.join(f'<path d="M40 {320 - i * 60} H400"/>' for i in range(1, 6))}</g>
<path class="vx-vec-line" d="M40 320 L330 80" stroke="#0F6B45" stroke-width="2.5"/>
<path class="vx-vec-head" d="M330 80 l-30 6 m30 -6 l-10 28" stroke="#0F6B45" stroke-width="2.5"/>
<path class="vx-vec-arc" d="M120 320 A80 80 0 0 0 102 270" stroke="#20CE88" stroke-width="1.5"/>
<path class="vx-vec-dash" d="M330 80 V320" stroke="#20CE88" stroke-dasharray="4 6"/>
<circle cx="40" cy="320" r="5" fill="#001501"/>
<text class="vx-vec-t1" x="132" y="300" fill="#0F6B45">direction</text>
<text class="vx-vec-t2" x="196" y="170" fill="#001501" transform="rotate(-39.6 196 170)">magnitude</text>
<text class="vx-vec-t3" x="340" y="214" fill="#6B786E">record</text>
</svg>
<figcaption>In mathematics, a vector has a direction and a magnitude. Every position VECTOR takes has both, and every one is recorded.</figcaption>
</figure>
</div>
<ol class="vx-pillars">{''.join(f'<li class="vx-reveal" style="--d: {i * 120}ms"><span class="vx-pk">{a}</span><h3>{b}</h3><p>{c}</p><span class="vx-pbar" aria-hidden="true"></span></li>' for i, (a, b, c) in enumerate(pillars))}</ol>
</div>
</section>"""

# ---------------------------------------------------------------- two desks with platform previews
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
desks = f"""<section id="desks" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Two desks', True)}{h2('Two desks, fully separate', True)}<p class="vx-p vx-p--dark">Two sides of VECTOR, each with its own capital, limits and record. The previews show what each desk sees.</p></div>
<div class="vx-desks">
<article class="vx-desk vx-reveal">{desk_trad}<div class="vx-desk-txt"><div class="vx-dk">Traditional markets</div><h3>Global macro futures</h3><p>Our core strategy. We form views on economic conditions, central bank policy, and market positioning and flows.</p><p>We trade those views through the deepest, centrally cleared futures markets: equity indices, currencies, interest rates, energy and precious metals.</p><p class="vx-cap">In the preview: the macro board, with markets, the central bank calendar and positioning side by side.</p></div></article>
<article class="vx-desk vx-reveal" style="--d: 140ms">{desk_new}<div class="vx-desk-txt"><div class="vx-dk">Non-traditional markets</div><h3>Digital assets and event markets</h3><p>A research-led desk for newer markets: crypto perpetual futures, on-chain activity and prediction markets.</p><p>It has its own capital, its own risk limits and its own track record, kept completely separate from the traditional desk. It only scales once it has proven itself on its own terms.</p><p class="vx-cap">In the preview: funding rates, on-chain flows and event-market probabilities, tracked on their own.</p></div></article>
</div>
<p class="vx-note">Previews are illustrative. Figures shown are examples, not live data.</p>
</div>
</section>"""

# ---------------------------------------------------------------- the platform: animated walkthrough
platform = f"""<section id="platform" class="vx-sec" style="background: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('The platform')}{h2('The VECTOR platform')}<p class="vx-p">From the first headline to the final record, in one environment. The walkthrough below follows a single idea through VECTOR.</p></div>
<div class="flow vx-reveal" aria-label="Illustrative walkthrough of the VECTOR platform">
<div class="flow-col"><div class="flow-k"><span>01</span>Market intelligence</div>
<div class="flow-card f-in" data-step="1"><span class="tag">News</span>Central bank holds rates; guidance softer than expected</div>
<div class="flow-card f-in" data-step="1"><span class="tag">Calendar</span>Inflation data due 13:30 UK time</div>
<div class="flow-card f-in" data-step="1"><span class="tag">Options</span>Positioning skewed to a stronger euro</div>
<div class="flow-card f-in" data-step="1"><span class="tag">Levels</span>Price testing a key resistance level</div></div>
<div class="flow-link" aria-hidden="true"><span></span></div>
<div class="flow-col"><div class="flow-k"><span>02</span>AI-assisted research</div>
<div class="flow-brief f-in" data-step="2"><div class="flow-brief-k">Brief · 14:01:52</div><p class="flow-type" data-text="Softer guidance with stretched positioning: risk of a pullback in the euro. Evidence: policy statement, options skew, key level."></p><div class="flow-src"><span>4 sources</span><span>Timestamped</span></div></div>
<div class="flow-human f-in" data-step="3"><b>Desk decision</b> Short euro futures. The view is the desk’s; the AI only summarises.</div></div>
<div class="flow-link" aria-hidden="true"><span></span></div>
<div class="flow-col"><div class="flow-k"><span>03</span>Trading floor</div>
<div class="flow-ticket f-in" data-step="3"><div class="flow-tk"><span>EUR futures</span><b>Short</b></div><div class="flow-tk"><span>Size</span><b>Set by volatility</b></div></div>
<ul class="flow-checks"><li class="f-in" data-step="4">Per-trade limit</li><li class="f-in" data-step="4">Portfolio limit</li><li class="f-in" data-step="4">Correlated themes cap</li><li class="f-in" data-step="4">Liquidity check</li></ul>
<div class="flow-log f-in" data-step="5"><span>Logged with reasoning</span><b>14:02:11</b></div><div class="flow-rec f-in" data-step="5">Reconciled against the broker at the close</div></div>
</div>
<p class="vx-note">Illustrative walkthrough. Headlines, times and positions are examples.</p>
<div class="vx-mods">
<div class="vx-mod vx-reveal"><div class="vx-mk"><span>01</span>Market intelligence</div><ul><li>Prices, news, options positioning, economic calendars and key levels in one timestamped view</li><li>AI-assisted research brings forward ideas and sums up events as they happen</li><li>The desk decides on the same evidence, at the same moment</li></ul></div>
<div class="vx-mod vx-reveal" style="--d: 120ms"><div class="vx-mk"><span>02</span>Risk discipline</div><ul><li>Limits are set before every decision and enforced automatically</li><li>AI tools inform research but never size a position or place an order</li></ul></div>
<div class="vx-mod vx-reveal" style="--d: 240ms"><div class="vx-mk"><span>03</span>Record and oversight</div><ul><li>Every decision is logged with its reasoning</li><li>Positions and cash are reconciled daily against the broker’s own statements</li><li>New strategies are tested against years of market history before they are used</li></ul></div>
</div>
</div>
</section>"""

# ---------------------------------------------------------------- risk + stress test
groups = [
    ('Before the trade', ['Every position is sized to its volatility, inside fixed per-trade and portfolio limits', 'Exposure is capped by market, by asset class and by correlated themes', 'We trade only the most liquid contracts, so any position can be exited cleanly']),
    ('During the trade', ['Daily loss limits and drawdown circuit breakers cut risk automatically', 'An emergency stop can halt the desk instantly', 'Stress tests are run against historical crises and sudden market gaps']),
    ('After the trade', ['Positions and cash are reconciled every day against the broker, and a second person reviews any mismatch', 'A full audit trail records what was decided, by whom and why']),
    ('Governance', ['Duties are separated: the person who trades cannot move cash, and oversight is independent of trading', 'AI tools inform research but never size a position or place an order', 'Every strategy passes a validation period before it gets capital', 'Assets are held with a tier-one, regulated broker on centrally cleared exchanges']),
]
rg = ''.join(f'<div class="rk-g vx-reveal" style="--d: {i * 90}ms"><h3><span>{i + 1:02d}</span>{t}</h3><ul>{"".join(f"<li>{x}</li>" for x in xs)}</ul></div>' for i, (t, xs) in enumerate(groups))
SCEN = [('gfc', 'Financial crisis, 2008'), ('covid', 'Pandemic shock, 2020'), ('rates', 'Rate shock, 2022'), ('gap', 'Overnight oil gap')]
risk = f"""<section id="risk" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Risk', True)}{h2('How we manage risk', True)}<p class="vx-p vx-p--dark">Risk is decided before the trade, enforced during it and checked after it. Try the rules on an example portfolio below.</p></div>
<div class="rk-grid">{rg}</div>
<div class="st vx-reveal" id="stress">
<div class="st-top"><div><div class="st-k">Stress test</div><h3>Put the rules under pressure</h3><p>Choose a scenario and adjust the settings. The model applies VECTOR’s rules to an example futures portfolio: volatility sizing, exposure caps and the daily loss limit.</p></div></div>
<div class="st-body">
<div class="st-ctl">
<div class="st-lbl">Scenario</div><div class="st-scen" role="group" aria-label="Scenario">{''.join(f'<button type="button" data-s="{k}" aria-pressed="{"true" if i == 0 else "false"}">{n}</button>' for i, (k, n) in enumerate(SCEN))}</div>
<label class="st-lbl" for="st-gross">Gross exposure <output id="st-gross-o">100%</output></label><input id="st-gross" type="range" min="50" max="200" step="10" value="100">
<label class="st-lbl" for="st-limit">Daily loss limit <output id="st-limit-o">2.0%</output></label><input id="st-limit" type="range" min="1" max="4" step="0.5" value="2">
<div class="st-book"><div class="st-lbl">Example portfolio</div><ul id="st-book"></ul></div>
</div>
<div class="st-out">
<div class="st-bar"><div class="st-bl"><span>Without rules</span><b id="st-raw">0%</b></div><div class="st-track"><i id="st-raw-bar"></i></div></div>
<div class="st-bar st-bar--v"><div class="st-bl"><span>With VECTOR rules</span><b id="st-vec">0%</b></div><div class="st-track"><i id="st-vec-bar"></i><em id="st-limit-mark"></em></div></div>
<ul class="st-flags" id="st-flags"></ul>
<p class="st-explain" id="st-explain"></p>
</div>
</div>
<p class="vx-note vx-note--dark">Illustrative model only. Scenario moves are stylised from past market events; the portfolio is an example. Results are not forecasts, back-tested performance or a guarantee of future losses being limited.</p>
</div>
</div>
</section>"""

# ---------------------------------------------------------------- I'ECO Capital
cap_points = [
    ('Strategy', 'Global macro futures at the core, traded through the deepest, centrally cleared markets. A systematic, rules-based research track runs alongside the discretionary desk.'),
    ('Track record first', 'Proprietary trading on I’ECO’s own capital comes first. It starts the track record, held at a third-party broker, before outside capital is accepted.'),
    ('Regulated structure', 'The investment vehicle will be set up with an established, regulated fund platform acting as the fund’s manager, so investors benefit from an independent layer of regulatory oversight from launch.'),
    ('Independent oversight', 'An independent administrator calculates the net asset value, an independent auditor signs off the accounts, and assets are held with a tier-one, regulated broker.'),
    ('Founding terms', 'Seed partners come in on founding terms: preferential economics in recognition of an early commitment. Final terms are set out in the fund’s offering documents.'),
    ('Room to grow', 'Over time, a standalone fund for institutional allocators, with more markets and strategies added. The non-traditional desk only receives separate capital once proven.'),
]
capital = f"""<section id="capital" class="vx-sec" style="background: #FFFFFF">
<div class="vx-in">
<div class="vx-split vx-split--rev">
<div class="vx-col vx-reveal">{eb('I’ECO Capital')}{h2('The fund that trades on VECTOR')}
<p class="vx-p">I’ECO Capital is I’ECO’s own investment fund, managed on VECTOR. It brings together the platform’s intelligence, its risk discipline and its independent record in a single, investable strategy.</p>
<p class="vx-p">It is built the way institutional investors expect a fund to be built: independent valuation, independent audit, segregated custody and regular reporting, with every decision traceable from evidence to outcome.</p></div>
<figure class="fund vx-reveal" aria-label="How I’ECO Capital is structured">
<svg viewBox="0 0 460 380" fill="none" aria-hidden="true">
<g class="fund-lines" stroke="#0F6B45" stroke-width="1.2"><path pathLength="1" d="M230 70 V150"/><path pathLength="1" d="M230 230 V300"/><path pathLength="1" d="M80 190 H140"/><path pathLength="1" d="M320 190 H380"/><path pathLength="1" d="M110 280 V300 H350 V280"/></g>
<g class="fund-nodes">
<rect x="160" y="20" width="140" height="50" fill="#F4F6F3" stroke="#D9DED8"/><text x="230" y="50" text-anchor="middle">Investors</text>
<rect x="140" y="150" width="180" height="80" fill="#001501"/><text x="230" y="186" text-anchor="middle" class="big">I’ECO Capital</text><text x="230" y="208" text-anchor="middle" class="sm acc">traded on VECTOR</text>
<rect x="0" y="165" width="80" height="50" fill="#F4F6F3" stroke="#D9DED8"/><text x="40" y="186" text-anchor="middle" class="sm">Regulated</text><text x="40" y="202" text-anchor="middle" class="sm">platform</text>
<rect x="380" y="165" width="80" height="50" fill="#F4F6F3" stroke="#D9DED8"/><text x="420" y="186" text-anchor="middle" class="sm">Tier-one</text><text x="420" y="202" text-anchor="middle" class="sm">broker</text>
<rect x="40" y="240" width="140" height="40" fill="#F4F6F3" stroke="#D9DED8"/><text x="110" y="265" text-anchor="middle" class="sm">Administrator · NAV</text>
<rect x="280" y="240" width="140" height="40" fill="#F4F6F3" stroke="#D9DED8"/><text x="350" y="265" text-anchor="middle" class="sm">Auditor · accounts</text>
<rect x="145" y="300" width="170" height="50" fill="#EEF9F3" stroke="#20CE88"/><text x="230" y="330" text-anchor="middle" class="sm">Client portal · reporting</text>
</g>
<circle class="fund-dot" r="4" fill="#20CE88"><animateMotion dur="4s" repeatCount="indefinite" path="M230 70 V150 M230 230 V300"/></circle>
</svg>
<figcaption>Independent parties around the fund: a regulated platform, an administrator for the net asset value, an auditor for the accounts and a tier-one broker for custody. Investors see it all in the client portal.</figcaption>
</figure>
</div>
<ul class="cap-grid">{''.join(f'<li class="vx-reveal" style="--d: {(i % 3) * 100}ms"><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(cap_points))}</ul>
</div>
</section>"""

# ---------------------------------------------------------------- reporting + client portal preview
nav_icons = ['Overview', 'Wealth', 'Deals', 'Documents']
stages = ['Initiation', 'Verification', 'NDA', 'Due diligence', 'Term sheet', 'Documentation', 'Closing', 'Completed']
portal = f"""<div class="pv" aria-label="Preview of the I’ECO client portal">
<div class="pv-bar"><i></i><i></i><i></i><span>portal.iecoinfo.com</span></div>
<div class="pv-app">
<aside class="pv-side"><div class="pv-logo">I’ECO</div>{''.join(f'<button type="button" class="pv-nav" data-v="{n.lower()}" aria-pressed="{"true" if i == 0 else "false"}">{n}</button>' for i, n in enumerate(nav_icons))}<div class="pv-rm"><span>Relationship manager</span>Your adviser, one message away</div></aside>
<div class="pv-main">
<div class="pv-view" data-v="overview">
<div class="pv-hi">Good morning. Here is your capital at a glance.</div>
<div class="pv-kpis"><div><span>Net asset value</span><b>$12.48M</b><em>Valued by the administrator</em></div><div><span>Latest statement</span><b>30 Nov</b><em>Monthly NAV statement</em></div><div><span>Next milestone</span><b>Term sheet</b><em>Due 18 Dec</em></div></div>
<div class="pv-chart"><div class="pv-ck"><span>Net asset value</span><span>12 months</span></div><svg viewBox="0 0 400 120" preserveAspectRatio="none"><defs><linearGradient id="pvg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#20CE88" stop-opacity=".25"/><stop offset="1" stop-color="#20CE88" stop-opacity="0"/></linearGradient></defs><path class="pv-area" d="M0 96 L36 90 L72 92 L108 80 L144 84 L180 70 L216 72 L252 58 L288 62 L324 46 L360 40 L400 30 L400 120 L0 120 Z" fill="url(#pvg)"/><path class="pv-line" d="M0 96 L36 90 L72 92 L108 80 L144 84 L180 70 L216 72 L252 58 L288 62 L324 46 L360 40 L400 30" stroke="#0F6B45" stroke-width="2" fill="none"/></svg></div>
</div>
<div class="pv-view" data-v="wealth" hidden>
<div class="pv-hi">Wealth management</div>
<div class="pv-alloc"><div class="pv-stack"><i style="--w: 38%; background: #001501"></i><i style="--w: 24%; background: #0F6B45"></i><i style="--w: 18%; background: #20CE88"></i><i style="--w: 12%; background: #9DB3A3"></i><i style="--w: 8%; background: #C9D1C9"></i></div>
<ul><li><i style="background: #001501"></i>Equity index futures<b>38%</b></li><li><i style="background: #0F6B45"></i>Interest rates<b>24%</b></li><li><i style="background: #20CE88"></i>Currencies<b>18%</b></li><li><i style="background: #9DB3A3"></i>Commodities<b>12%</b></li><li><i style="background: #C9D1C9"></i>Cash at custodian<b>8%</b></li></ul></div>
<div class="pv-kpis pv-kpis--sm"><div><span>Cash at custodian</span><b>$1.0M</b></div><div><span>Margin in use</span><b>14%</b></div></div>
</div>
<div class="pv-view" data-v="deals" hidden>
<div class="pv-hi">Deals</div>
<div class="pv-deal"><div class="pv-dt"><b>Senior debt facility</b><span>$50.0M · in progress</span></div><ol class="pv-steps">{''.join(f'<li class="{"done" if i < 4 else ("now" if i == 4 else "")}"><span></span>{st}</li>' for i, st in enumerate(stages))}</ol></div>
<div class="pv-deal pv-deal--done"><div class="pv-dt"><b>Trade finance line</b><span>$20.0M · completed</span></div><div class="pv-full"><i></i></div></div>
</div>
<div class="pv-view" data-v="documents" hidden>
<div class="pv-hi">Documents</div>
<ul class="pv-docs"><li><span>Monthly NAV statement</span><em>November 2026</em><b>PDF</b></li><li><span>Quarterly investor letter</span><em>Q3 2026</em><b>PDF</b></li><li><span>Risk review</span><em>Q3 2026</em><b>PDF</b></li><li><span>Audited financial statements</span><em>Year ended 2025</em><b>PDF</b></li><li><span>Term sheet, senior debt facility</span><em>Draft 2</em><b>PDF</b></li></ul>
</div>
</div>
</div>
</div>"""
cad = [('Monthly', 'Performance and NAV statement, calculated by an independent administrator'),
       ('Quarterly', 'Investor letter with performance attribution, risk review and market outlook'),
       ('Annually', 'Audited financial statements'),
       ('Always', 'A secure investor portal holding every statement and document')]
reporting = f"""<section id="reporting" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Investor reporting', True)}{h2('Independent, regular and clear', True)}<p class="vx-p vx-p--dark">Investors don’t need a live screen to trust their capital. They need independent, regular and clear reporting, and one place to find it.</p></div>
<div class="pv-wrap vx-reveal">{portal}<p class="vx-note vx-note--dark">Preview of the client portal with example figures. Select a tab to look around.</p></div>
<div class="pv-explain">
<div class="vx-reveal"><h3>One login, everything in view</h3><p>The client portal brings capital and deals together. <b>Overview</b> shows the net asset value, the latest statement and the next milestone, with performance over time. <b>Wealth</b> breaks the portfolio down by asset class, with cash held at the custodian and margin in use. <b>Deals</b> follows each mandate step by step, from initiation and NDA to term sheet, documentation and closing. <b>Documents</b> holds every statement, letter and agreement.</p></div>
<ul class="cad vx-reveal" style="--d: 120ms">{''.join(f'<li><span>{a}</span><p>{b}</p></li>' for a, b in cad)}</ul>
</div>
</div>
</section>"""

# ---------------------------------------------------------------- the pitch: bigger picture + seed partners
seed = f"""<section id="seed" class="vx-sec" style="background: #FFFFFF">
<div class="vx-in">
<div class="pitch">
<div class="pitch-l vx-reveal">{eb('Seed partners')}{h2('Backing VECTOR from day one')}
<blockquote class="pitch-q">Markets reward discipline more than prediction.</blockquote>
<p class="vx-p">VECTOR is built to make that discipline systematic: one environment where research, risk and records live together, and where each new market, data source and strategy plugs in without rebuilding what already works. We start with the most liquid markets in the world and expand step by step, only once each step is proven.</p>
<p class="vx-p">We are opening early conversations with a small group of seed partners. They are professional and sophisticated investors who want to back the strategy from the beginning, on founding terms.</p>
</div>
<div class="pitch-r">
<div class="pitch-card vx-reveal"><div class="pitch-k">What seed capital builds</div>
<div class="pitch-use"><span>01</span><div><b>The VECTOR software</b><p>Research and data, post-quantum security, AI-assisted research tools and the infrastructure that will carry VECTOR to other investment managers and hedge funds.</p></div></div>
<div class="pitch-use"><span>02</span><div><b>I’ECO Capital</b><p>The fund vehicle with an established regulated platform, an independent administrator and auditor, and the independently verified track record that institutional allocators require.</p></div></div></div>
<div class="pitch-card pitch-card--soft vx-reveal" style="--d: 120ms"><div class="pitch-k">What seed partners receive</div>
<ul class="pitch-get"><li>Founding terms in I’ECO Capital, set out in the offering documents</li><li>Direct access to the team behind VECTOR</li><li>The same independent, regular reporting as every investor, in the client portal</li></ul></div>
</div>
</div>
<div class="seed-form vx-reveal">
<details class="gate">
<summary>Register interest: professional investors only</summary>
<form data-seed novalidate>
<fieldset class="sf-cat"><legend>I am</legend>
<label><input type="radio" name="investor-type" value="An investment professional" required> <span>An investment professional</span></label>
<label><input type="radio" name="investor-type" value="A certified high-net-worth investor" required> <span>A certified high-net-worth investor</span></label>
<label><input type="radio" name="investor-type" value="A certified or self-certified sophisticated investor" required> <span>A certified or self-certified sophisticated investor</span></label>
</fieldset>
<div class="ef-grid"><div class="ef"><label for="v-name">Full name</label><input id="v-name" name="name" type="text" required autocomplete="name"></div><div class="ef"><label for="v-org">Organisation</label><input id="v-org" name="org" type="text" required autocomplete="organization"></div><div class="ef"><label for="v-email">Email</label><input id="v-email" name="email" type="email" required autocomplete="email"></div></div>
<div class="hp" aria-hidden="true"><label for="v-website">Website</label><input id="v-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<label class="consent"><input type="checkbox" name="confirm" required> <span>I confirm that the category I have selected applies to me, and I agree that I’ECO may use these details to contact me, in line with the <a href="https://www.iecoinfo.com/privacy-policy" target="_blank" rel="noopener">Privacy Policy</a>.</span></label>
<div class="form-error" role="alert" hidden></div>
<button type="submit" class="submit">Send</button>
</form>
<p data-done hidden role="status">Thank you. Your interest has been registered and we will be in touch.</p>
</details>
<p class="seed-legal">This section is directed only at investment professionals and certified high-net-worth or sophisticated investors. I’ECO does not currently manage third-party capital. Nothing on this page is an offer or solicitation to invest.</p>
</div>
</div>
</section>"""

a = s.index('<section id="top"'); b = s.index('<section id="connect"')
s = s[:a] + '\n\n'.join([hero, about, desks, platform, risk, capital, reporting, seed]) + '\n\n' + s[b:]
s = re.sub(r'<title>[^<]*</title>', '<title>I\'ECO Holdings | VECTOR</title>', s, count=1)
if 'assets/vector.js' not in s:
    s = s.replace('<script src="assets/contact.js" defer></script>', '<script src="assets/contact.js" defer></script>\n<script src="assets/vector.js" defer></script>')
open(PATH, 'w', encoding='utf-8').write(s)
print('VECTOR page built')
