"""VECTOR page sections other than the platform, the bank and the portal."""
import html, json, re
import vx_common
from vx_common import T, A, eb, h2, TICK

BTN = 'display: inline-flex; align-items: center; min-height: 58px; padding: 0 36px; text-decoration: none; text-transform: uppercase; letter-spacing: 2.5px; font-size: 13px; font-weight: 500'


def emblem(orbit_svg):
    """The site's own orbit rings (identical shape and rotation), with VECTOR's bearing instrument at the centre:
    a ring of fine ticks and a heading that turns to a new direction every few seconds, leaving a fading trace."""
    ticks = []
    for d in range(0, 360, 5):
        long = d % 30 == 0
        r1, r2 = (150, 166) if long else (156, 164)
        ticks.append(f'<line x1="380" y1="{380 - r1}" x2="380" y2="{380 - r2}" transform="rotate({d} 380 380)" stroke="#20CE88" stroke-opacity="{.55 if long else .25}" stroke-width="{1.4 if long else 1}"/>')
    inst = (f'<svg class="vxe-inst" viewBox="0 0 760 760" width="760" height="760" fill="none" aria-hidden="true">'
            f'<g class="vxe-ticks">{"".join(ticks)}</g>'
            f'<circle cx="380" cy="380" r="118" stroke="#20CE88" stroke-opacity=".18"/>'
            f'<path class="vxe-arc" d="" stroke="#20CE88" stroke-opacity=".5" stroke-width="2"/>'
            f'<g class="vxe-ghost"><line x1="380" y1="380" x2="380" y2="226" stroke="#20CE88" stroke-opacity=".22" stroke-width="1.5"/></g>'
            f'<g class="vxe-needle"><line x1="380" y1="380" x2="380" y2="214" stroke="#20CE88" stroke-width="2"/><path d="M371 232 380 206 389 232" fill="#20CE88"/><circle cx="380" cy="206" r="16" stroke="#20CE88" stroke-opacity=".35"/></g>'
            f'<circle cx="380" cy="380" r="7" fill="#20CE88"/><circle cx="380" cy="380" r="16" stroke="#20CE88" stroke-opacity=".45"/></svg>')
    return f'<div class="hero-art vxe" aria-hidden="true">{orbit_svg}{inst}</div>'


def hero(orbit_svg):
    proof = [('Two desks, one intelligence layer', 'Futures and digital assets, read from the same evidence'),
             ('Every order passes four risk checks', 'A thesis, a stop and a target before anything is sent'),
             ('Independently valued and audited', 'Reported to investors through the client portal')]
    # the standard hero: the same orbit rings, position and size as every other page
    return f"""<section id="top" class="hero" style="background: #001501; color: #FFFFFF; position: relative; overflow: hidden">
<div class="hero-art" style="position: absolute; right: -160px; top: -220px">{orbit_svg}</div>
<div style="position: relative; max-width: 1200px; margin: 0 auto; padding: 200px 32px 112px; display: flex; flex-direction: column; gap: 24px">
<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88">{T('Money management')}</div>
<h1 style="margin: 0; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 84px; line-height: 1.02; font-weight: 400; letter-spacing: -0.01em">VECTOR</h1>
<div style="font-family: 'Cormorant Garamond', Georgia, serif; font-style: italic; font-size: 28px; line-height: 1.2; color: #20CE88; letter-spacing: -0.01em">{T('Intelligence. Discipline. Evidence.')}</div>
<p style="margin: 0; max-width: 720px; font-size: 20px; line-height: 1.65; color: #DCE5DD">{T('The platform behind I\'ECO Capital. VECTOR turns global market intelligence into disciplined, fully evidenced investment decisions, in one quantum-resistant environment: built for our own fund first and, in time, for the investment managers and hedge funds who look after client capital.')}</p>
<div style="display: flex; flex-wrap: wrap; gap: 12px"><a class="vx-btn vx-btn--light" href="#seed" style="{BTN}">{T('Become a seed partner')}</a><a class="vx-btn vx-btn--line" href="#platform" style="{BTN}">{T('Watch the platform')}</a></div>
<ul class="vx-proof">{''.join(f'<li><b>{T(a)}</b><span>{T(b)}</span></li>' for a, b in proof)}</ul>
</div>
</section>"""


def intelligence(today_html):
    steps = [('Intelligence', 'Prices, news, positioning and the economic calendar arrive in one timestamped view. AI-assisted research sums up what matters as it happens, so every decision starts from the same evidence.'),
             ('Discipline', 'Before any order, VECTOR sizes the position to its volatility and checks it against per-trade, portfolio and correlated-theme limits. Judgement chooses the direction; the rules decide how much.'),
             ('Evidence', 'Every decision is logged with its reasoning and reconciled daily against the broker’s own statements, building a track record that can be verified independently.')]
    facts = [('Built for', 'I\'ECO Capital first; investment managers and hedge funds in time'), ('Security', 'Designed around the NIST post-quantum standards'), ('Infrastructure', 'Dedicated London servers and an institutional brokerage account'), ('AI', 'Researches and summarises; never sizes or places an order')]
    return f"""<section id="about" class="vx-sec" style="background: #FFFFFF">
<div class="vx-in">
<div class="ab">
<div class="ab-txt vx-reveal">{eb('The intelligence software')}{h2('Quantum-resistant intelligence for money management')}
<p class="vx-p">{T('VECTOR is the software I\'ECO is building to manage money with discipline. It brings market intelligence, risk control and a complete record of every decision into one secure environment: first for our own fund, I\'ECO Capital, and in time for investment managers and hedge funds who look after client funds.')}</p>
<p class="vx-p">{T('It grows out of our advisory work. I\'ECO works with commercial banks and development finance institutions around the world, which means reading currencies, rates, commodities and policy every day. VECTOR turns that understanding into a structured, repeatable process.')}</p>
<p class="vx-p">{T('Client funds call for security that lasts. VECTOR is designed around the post-quantum encryption standards published by NIST in 2024, so strategies, positions and client data stay protected as computing power advances.')}</p>
</div>
<figure class="ab-fig vx-reveal" style="--d: 120ms">{today_html}<figcaption>{T('The Today screen, recreated with example content.')}</figcaption></figure>
</div>
<ol class="ab-steps" role="tablist" aria-label="{A('How VECTOR works')}">{''.join(f'<li><button type="button" role="tab" data-z="{i}" aria-selected="{"true" if i == 0 else "false"}"><span class="ab-n">{i + 1}</span><b>{T(a)}</b><span class="ab-d">{T(b)}</span><span class="ab-bar" aria-hidden="true"></span></button></li>' for i, (a, b) in enumerate(steps))}</ol>
<dl class="ab-facts">{''.join(f'<div><dt>{T(a)}</dt><dd>{T(b)}</dd></div>' for a, b in facts)}</dl>
</div>
</section>"""


def spark(vals, w=64, h=20):
    lo, hi = min(vals), max(vals)
    return ' '.join(f'{w * i / (len(vals) - 1):.1f},{h - 2 - (h - 4) * (v - lo) / (hi - lo or 1):.1f}' for i, v in enumerate(vals))


def desks():
    wl = [('ES', '6,869.75', '+0.84%', [1, 3, 2, 4, 5, 4, 6, 7]), ('NQ', '25,402.75', '+1.13%', [2, 1, 3, 4, 3, 5, 6, 8]), ('ZN', '111.890', '+0.21%', [3, 2, 2, 3, 4, 4, 5, 5]),
          ('6E', '1.15870', '+0.32%', [2, 3, 3, 4, 4, 5, 5, 6]), ('CL', '63.17', '+1.46%', [2, 2, 3, 2, 4, 5, 5, 7]), ('GC', '4,241.3', '+0.38%', [3, 4, 3, 4, 5, 4, 5, 6])]
    wl_h = ''.join(f'<div class="mo-r"><b>{a}</b><svg viewBox="0 0 64 20"><polyline points="{spark(v)}" class="{"dn" if c.startswith("−") else ""}"/></svg><span>{b}</span><em class="{"down" if c.startswith("−") else "up"}">{c}</em></div>' for a, b, c, v in wl)
    cb = [('Fed', 'Wed 19:00', 'Hold', 93), ('ECB', 'Thu 13:15', 'Cut 25bp', 61), ('BoE', 'Thu 12:00', 'Hold', 78), ('BoJ', 'Fri 03:00', 'Hike 25bp', 34)]
    cb_h = ''.join(f'<div class="mo-cb"><b>{a}</b><span>{T(b)}</span><em>{T(c)}</em><i style="--w: {p}%"></i><strong>{p}%</strong></div>' for a, b, c, p in cb)
    pos = [('ES', 1.2), ('ZN', -0.8), ('6E', 1.9), ('CL', 0.4), ('GC', 1.1)]
    pos_h = ''.join(f'<div class="mo-z"><b>{a}</b><span><i class="{"neg" if v < 0 else ""}{" hot" if abs(v) > 1.5 else ""}" style="--w: {abs(v) / 2.5 * 50:.0f}%"></i></span><em>{v:+.1f}</em></div>' for a, v in pos)
    curve = [(2, 3.52), (5, 3.61), (10, 3.94), (30, 4.58)]
    cv = ' '.join(f'{10 + i * 60},{60 - (y - 3.4) * 40:.1f}' for i, (_, y) in enumerate(curve))
    fut = f"""<div class="mo-ui"><div class="mo-bar"><span class="mo-logo">VECTOR</span><span>{T('Futures desk')}</span><em><i></i>{T('Live')}</em></div>
<div class="mo-grid">
<div class="mo-p"><div class="mo-k">{T('Watchlist')}</div>{wl_h}</div>
<div class="mo-p"><div class="mo-k">{T('Central banks, market-implied')}</div>{cb_h}</div>
<div class="mo-p"><div class="mo-k">{T('Macro intelligence')}</div><div class="mo-m"><span>{T('US inflation surprise')}</span><b class="down">−0.2pp</b></div><div class="mo-m"><span>{T('US growth nowcast')}</span><b>2.1%</b></div><div class="mo-m"><span>{T('Euro area nowcast')}</span><b>0.9%</b></div>
<div class="mo-curve"><svg viewBox="0 0 200 70"><polyline points="{cv}"/>{''.join(f'<circle cx="{10 + i * 60}" cy="{60 - (y - 3.4) * 40:.1f}" r="2.5"/><text x="{10 + i * 60}" y="69" text-anchor="middle">{m}y</text>' for i, (m, y) in enumerate(curve))}</svg><span>{T('US Treasury curve')}</span></div></div>
<div class="mo-p"><div class="mo-k">{T('Positioning, z-score')}</div>{pos_h}<div class="mo-note">{T('Euro positioning crowded')}</div></div>
</div></div>"""
    fund = [('BTC', 0.0100, 10.95), ('ETH', 0.0080, 8.76), ('SOL', -0.0040, -4.38), ('HYPE', 0.0150, 16.43)]
    fund_h = ''.join(f'<div class="mo-f"><b>{a}</b><span><i class="{"neg" if v < 0 else ""}" style="--w: {abs(v) / 0.016 * 100:.0f}%"></i></span><em class="{"down" if v < 0 else "up"}">{v:+.3f}%</em><small>{y:+.1f}% {T("ann.")}</small></div>' for a, v, y in fund)
    flows = [34, -22, 18, -40, -12, 26, -30, -48, -18, 12, -26, -36]
    bw = 200 / len(flows)
    fl_h = '<svg viewBox="0 0 200 64" preserveAspectRatio="none"><line x1="0" y1="32" x2="200" y2="32"/>' + ''.join(f'<rect class="{"neg" if v < 0 else ""}" x="{i * bw + 2:.1f}" y="{32 - v * 0.55 if v > 0 else 32:.1f}" width="{bw - 4:.1f}" height="{abs(v) * 0.55:.1f}"/>' for i, v in enumerate(flows)) + '</svg>'
    ev = [('Fed cut by March', 62, '$41.2M'), ('US CPI below 3% in Q1', 71, '$18.7M'), ('ECB cut in January', 41, '$9.3M')]
    ev_h = ''.join(f'<div class="mo-e"><span>{T(a)} <em>{T("vol.")} {v}</em></span><b>{p}%</b><div><i style="--w: {p}%"></i></div></div>' for a, p, v in ev)
    dig = f"""<div class="mo-ui"><div class="mo-bar"><span class="mo-logo">VECTOR</span><span>{T('Digital assets and event markets')}</span><em><i></i>{T('Live')}</em></div>
<div class="mo-grid">
<div class="mo-p"><div class="mo-k">{T('Perpetual funding, 8h')}</div>{fund_h}</div>
<div class="mo-p"><div class="mo-k">{T('Leverage and basis')}</div><div class="mo-m"><span>{T('BTC open interest, 24h')}</span><b class="down">−33.1%</b></div><div class="mo-m"><span>{T('BTC futures basis, ann.')}</span><b>6.2%</b></div><div class="mo-m"><span>{T('Liquidations, 24h')}</span><b>$1.84bn</b></div><div class="mo-m"><span>{T('Stablecoin supply, 7d')}</span><b class="up">+$1.2bn</b></div></div>
<div class="mo-p"><div class="mo-k">{T('Exchange net flows, BTC')}</div><div class="mo-flows">{fl_h}</div><div class="mo-note">{T('Coins leaving exchanges: supply tightening')}</div></div>
<div class="mo-p"><div class="mo-k">{T('Event markets')}</div>{ev_h}</div>
</div></div>"""

    def mon(ui, side):
        return f'<div class="mon mon--{side}"><div class="mon-frame"><div class="mon-screen">{ui}</div><span class="mon-cam"></span></div><div class="mon-neck"></div><div class="mon-foot"></div></div>'
    txt_f = (T('Global macro futures'), T('Traditional markets'),
             T('Our core strategy. We form views on economic conditions, central bank policy, and market positioning and flows, and trade them through the deepest, centrally cleared futures markets: equity indices, currencies, interest rates, energy and precious metals.'),
             [T('Watchlist: the six core contracts, live, with their intraday trend'), T('Central banks: each meeting with the outcome the market is pricing'), T('Macro intelligence: inflation surprises, growth nowcasts and the yield curve'), T('Positioning: how crowded each market is, so the desk knows when a move may reverse')])
    txt_d = (T('Digital assets and event markets'), T('Non-traditional markets'),
             T('A research-led desk for newer markets: crypto perpetual futures, on-chain activity and prediction markets. It reads the same macro intelligence, alongside data of its own, and keeps its own capital, limits and track record. It only scales once proven on its own terms.'),
             [T('Funding: what leveraged traders pay to hold positions, a guide to crowding'), T('Leverage and basis: open interest, liquidations and the futures premium'), T('On-chain flows: coins moving on to or off exchanges'), T('Event markets: probabilities on central bank and inflation outcomes')])

    def txt(t):
        return f'<div class="dk2-t"><div class="vx-dk">{t[1]}</div><h3>{t[0]}</h3><p>{t[2]}</p><ul>{"".join(f"<li>{x}</li>" for x in t[3])}</ul></div>'
    how = [('One view of the world', 'A central bank decision moves rates, currencies and digital assets at the same moment. Both desks see it in the same timestamped view.'),
           ('The same rules on both sides', 'Volatility sizing, loss limits, circuit breakers and the audit trail apply to both desks, each calibrated to its own markets.'),
           ('Fully separate books', 'Each desk has its own capital, limits and record, so one can never draw on the other’s capital or hide the other’s results.')]
    chips = ['Economic conditions', 'Central bank policy', 'Positioning and flows', 'News and the calendar', 'AI-assisted research']
    return f"""<section id="desks" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Two desks', True)}{h2('Two desks, one intelligence', True)}<p class="vx-p vx-p--dark">{T('VECTOR runs two desks side by side on one screen. Each has its own markets and its own limits; both read the world through the same intelligence layer.')}</p></div>
<div class="dk2">
<div class="uw mon" aria-label="{A(T('Two desks on one curved ultrawide display'))}" role="img">
<div class="uw-screen"><div class="uw-half uw-l"><div class="mon-screen">{fut}</div></div><div class="uw-half uw-r"><div class="mon-screen">{dig}</div></div><span class="uw-sheen" aria-hidden="true"></span></div>
<div class="uw-neck" aria-hidden="true"></div><div class="uw-foot" aria-hidden="true"></div></div>
<div class="dk2-desk"><span class="dk2-surface"></span><div class="dk2-shared"><b>{T('One intelligence layer feeds both screens')}</b><span>{' · '.join(T(c) for c in chips)}</span></div></div>
<div class="dk2-txt">{txt(txt_f)}{txt(txt_d)}</div>
<ul class="dk-how">{''.join(f'<li><b>{T(a)}</b><p>{T(b)}</p></li>' for a, b in how)}</ul>
</div>
<p class="vx-note vx-note--dark">{T('Screens are illustrative. Figures shown are examples, not live data.')}</p>
</div>
</section>"""


def risk():
    groups = [
        ('Before the trade', ['Every position is sized to its volatility, inside fixed per-trade and portfolio limits', 'Exposure is capped by market, by asset class and by correlated themes', 'We trade only the most liquid contracts, so any position can be exited cleanly']),
        ('During the trade', ['Daily loss limits and drawdown circuit breakers cut risk automatically', 'An emergency stop can halt the desk instantly', 'Stress tests are run against historical crises and sudden market gaps']),
        ('After the trade', ['Positions and cash are reconciled every day against the broker, and a second person reviews any mismatch', 'A full audit trail records what was decided, by whom and why']),
        ('Governance', ['Duties are separated: the person who trades cannot move cash, and oversight is independent of trading', 'AI tools inform research but never size a position or place an order', 'Every strategy passes a validation period before it gets capital', 'Assets are held with a tier-one, regulated broker on centrally cleared exchanges']),
    ]
    k, parts = 0, []
    for t, xs in groups:
        lis = []
        for x in xs:
            lis.append(f'<li style="--i: {k}"><span class="rk-tick">{TICK}</span><span class="rk-t">{T(x)}</span></li>')
            k += 1
        parts.append(f'<div class="rk-g"><h3>{T(t)}</h3><ul>{"".join(lis)}</ul></div>')
    SC = [('gfc', 'Financial crisis, 2008'), ('covid', 'Pandemic shock, 2020'), ('rates', 'Rate shock, 2022'), ('gap', 'Overnight oil gap')]
    CO = [('static', 'Static allocation'), ('stops', 'Fixed stop-losses'), ('voltgt', 'Volatility targeting')]
    i18n = {
        'scen': {'gfc': T('Ten trading days stylised from October 2008: equities and energy fall hard while government bonds rally, which hurts a short bond position.'),
                 'covid': T('Ten trading days stylised from March 2020, starting with the overnight collapse in oil and the sharpest swings in equities in decades.'),
                 'rates': T('Ten trading days stylised from 2022: inflation forces rates higher, equities and bonds fall together and the dollar strengthens.'),
                 'gap': T('Oil reopens sharply lower after an overnight event, before anyone can trade, then settles over the following days.')},
        'cdesc': {'static': T('Keeps the same positions whatever happens. Common in long-only portfolios that rebalance on a calendar.'),
                  'stops': T('Closes each position after an 8% move against it. Widely used by discretionary traders. An overnight gap can jump straight past the stop.'),
                  'voltgt': T('Scales the whole book to a fixed volatility. Widely used by systematic funds. It reacts only once volatility has risen, and has no limit on any single position.')},
        'cname': {'static': T('Static allocation'), 'stops': T('Fixed stop-losses'), 'voltgt': T('Volatility targeting')},
        'name': {'eq': T('Long equity index futures'), 'rt': T('Short government bond futures'), 'fx': T('Long US dollar futures'), 'en': T('Long energy futures'), 'mt': T('Long gold futures')},
        'rows': [T('Result after ten days'), T('Worst single day'), T('Largest fall from peak'), T('Average gross exposure'), T('Risk actions taken')],
        'stops': T('stops'), 'cont': T('Continuous'), 'start': T('Start'), 'day': T('Day'), 'breaker': T('VECTOR circuit breaker'),
        'acts': {'limit': T('Loss limit'), 'resize': T('Resized'), 'breaker': T('Breaker')},
        'f_before': T('Before the event: positions sized to volatility and the equity and energy theme capped, gross exposure {a} → {b}'),
        'f_resize': T('Day {d}: volatility has risen, so the book is scaled down before the next move'),
        'f_limit': T('Day {d}: daily loss limit reached at {l} during the session; the desk de-risks by half'),
        'f_gap': T('Day {d}: the market opened beyond the {l} limit overnight; the desk de-risks by half at the open'),
        'f_breaker': T('Day {d}: circuit breaker at {b} from peak; the book is closed for review'),
        'f_idle': T('Circuit breaker armed at {b} from peak, three times the daily limit, and not needed'),
        'e_better': T('Here VECTOR’s largest fall from peak is {x} points smaller than {c}.'),
        'e_same': T('Here both approaches hold the fall to a similar size.'),
        'e_stops': T('Stops act only after each position has already lost 8%.'),
        'e_voltgt': T('Volatility targeting cuts risk too, but only once volatility has already risen.'),
        'e_static': T('A static book takes the whole move.'),
        'tip': T('Day {d}'),
    }
    blob = html.escape(json.dumps(i18n, ensure_ascii=False), quote=True)
    steps = [('Choose a crisis', 'Each scenario is ten trading days of moves stylised from a real market event.'),
             ('Choose an approach to compare', 'Three ways of managing risk that are widely used elsewhere.'),
             ('Adjust the settings', 'Change how much is invested and how much VECTOR may lose in a day, then read the results.')]
    return f"""<section id="risk" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Risk', True)}{h2('How we manage risk', True)}<p class="vx-p vx-p--dark">{T('The best test of a risk framework is a crisis. Run VECTOR’s rules through four of them, side by side with approaches other managers use, and see what each would have done to the same portfolio.')}</p></div>
<div class="st" id="stress" data-i18n="{blob}">
<ol class="st-how">{''.join(f'<li><span>{i + 1}</span><b>{T(a)}</b><p>{T(b)}</p></li>' for i, (a, b) in enumerate(steps))}</ol>
<div class="st-body">
<div class="st-ctl">
<div class="st-lbl">{T('Scenario')}</div><div class="st-scen" role="group" aria-label="{A('Scenario')}">{''.join(f'<button type="button" data-s="{a}" aria-pressed="{"true" if i == 0 else "false"}">{T(b)}</button>' for i, (a, b) in enumerate(SC))}</div>
<div class="st-lbl">{T('Compare with')}</div><div class="st-comp" role="group" aria-label="{A('Approach to compare')}">{''.join(f'<button type="button" data-c="{a}" aria-pressed="{"true" if i == 1 else "false"}">{T(b)}</button>' for i, (a, b) in enumerate(CO))}</div>
<p class="st-cdesc" id="st-cdesc"></p>
<label class="st-lbl" for="st-gross">{T('Gross exposure')} <output id="st-gross-o">100%</output></label><input id="st-gross" type="range" min="50" max="200" step="10" value="100">
<label class="st-lbl" for="st-limit">{T('VECTOR daily loss limit')} <output id="st-limit-o">2.0%</output></label><input id="st-limit" type="range" min="1" max="4" step="0.5" value="2">
<div class="st-book"><div class="st-lbl">{T('Example portfolio, after VECTOR’s sizing')}</div><ul id="st-book"></ul></div>
</div>
<div class="st-out">
<div class="st-legend"><span class="v">VECTOR</span><span class="c" id="st-cname">{T('Fixed stop-losses')}</span><span class="z">{T('Shaded: VECTOR below its peak')}</span></div>
<div class="st-cw"><svg class="st-chart" id="st-chart" viewBox="0 0 600 280" role="img" aria-label="{A('Portfolio value through the scenario under both approaches')}"></svg><div class="st-tip" hidden></div></div>
<table class="st-tab"><thead><tr><th></th><th>VECTOR</th><th id="st-cth">{T('Fixed stop-losses')}</th></tr></thead><tbody id="st-tab"></tbody></table>
</div>
</div>
<div class="st-read"><ul class="st-flags" id="st-flags"></ul><p class="st-explain" id="st-explain"></p></div>
<details class="st-method"><summary>{T('How the model works')}</summary><p>{T('The example book holds equity index, government bond, US dollar, energy and gold futures. Each scenario is ten trading days of moves stylised from the named event, traded through eight intraday steps a day. Volatility is estimated from the moves so far, so every approach only knows what has already happened. VECTOR sizes each position so no single market dominates the risk, caps correlated themes at 40% of gross exposure, scales the book to its volatility, halves risk when the daily loss limit is reached during a session, and closes the book if the fall from peak reaches three times that limit. Stop-losses close each position after an 8% adverse move; an overnight gap fills beyond the stop. Volatility targeting scales the whole book to a fixed volatility, with no limit on individual positions.')}</p></details>
<p class="vx-note">{T('Illustrative model only. Scenario moves are stylised from past market events and the portfolio is an example. Results are not forecasts, back-tested performance or a guarantee that losses will be limited.')}</p>
</div>
<div class="rk-after"><h3 class="rk-title">{T('The rules behind the result')}</h3><p class="vx-p vx-p--dark">{T('Risk is decided before the trade, enforced during it and checked after it. Each rule runs on every order, on both desks.')}</p></div>
<div class="rk-grid" id="rk">{''.join(parts)}</div>
</div>
</section>"""


def seed_form():
    """Register interest: a short, structured form in three parts."""
    opt = lambda xs: ''.join(f'<option value="{A(x)}">{T(x)}</option>' for x in xs)
    types = ['Private investor', 'Family office', 'Venture capital fund', 'Hedge fund or asset manager', 'Corporate or strategic investor',
             'Pension fund, insurer or endowment', 'Angel network or syndicate', 'Other']
    interest = ['The VECTOR platform', 'I\'ECO Capital', 'Both']
    step = ['Receive the seed brief', 'A call with the founders', 'A platform demonstration']
    cats = ['An investment professional', 'A certified high-net-worth investor', 'A certified or self-certified sophisticated investor']
    sel = lambda i, lab, xs, req=True: (f'<div class="ef"><label for="{i}">{T(lab)}{"" if req else " <span class=\"opt\">" + T("Optional") + "</span>"}</label>'
                                         f'<select id="{i}" name="{i[2:]}"{" required" if req else ""}><option value="">{T("Choose one")}</option>{opt(xs)}</select></div>')
    inp = lambda i, lab, typ='text', ac='', req=True: (f'<div class="ef"><label for="{i}">{T(lab)}{"" if req else " <span class=\"opt\">" + T("Optional") + "</span>"}</label>'
                                                        f'<input id="{i}" name="{i[2:]}" type="{typ}"{" required" if req else ""}{f" autocomplete=\"{ac}\"" if ac else ""}></div>')
    return f"""<form data-seed novalidate class="sf">
<div class="sf-sec"><span>01</span><b>{T('About you')}</b></div>
<div class="ef-grid">{inp('v-name', 'Full name', ac='name')}{inp('v-org', 'Organisation', ac='organization')}{inp('v-email', 'Work email', 'email', 'email')}{inp('v-phone', 'Telephone', 'tel', 'tel', False)}
{sel('v-type', 'Type of investor', types)}{inp('v-country', 'Country of residence', ac='country-name')}</div>
<div class="sf-sec"><span>02</span><b>{T('Your interest')}</b></div>
<div class="ef-grid">{sel('v-interest', 'Interested in', interest)}{sel('v-step', 'Preferred first step', step)}
<div class="ef ef--full"><label for="v-note">{T('Anything you would like us to know')} <span class="opt">{T('Optional')}</span></label><textarea id="v-note" name="note" rows="3"></textarea></div></div>
<div class="sf-sec"><span>03</span><b>{T('Confirmation')}</b></div>
<fieldset class="sf-cat"><legend>{T('I am')}</legend>{''.join(f'<label><input type="radio" name="investor-type" value="{A(x)}" required> <span>{T(x)}</span></label>' for x in cats)}</fieldset>
<div class="hp" aria-hidden="true"><label for="v-website">Website</label><input id="v-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<label class="consent"><input type="checkbox" name="confirm" required> <span>{T('I confirm that the category I have selected applies to me, and I agree that I\'ECO may use these details to contact me, in line with the')} <a href="https://www.iecoholdings.com/privacy-policy" target="_blank" rel="noopener">{T('Privacy Policy')}</a>.</span></label>
<div class="form-error" role="alert" hidden></div>
<button type="submit" class="submit">{T('Register interest')}</button>
</form>
<div data-done hidden role="status" class="sf-done"><b>{T('Thank you.')}</b><p>{T('Your interest is registered. A member of the founding team will be in touch personally.')}</p></div>"""


def seed(old_seed_section):
    """The pitch as a brief on screen, beside a short register-interest form, then the legal text."""
    form = seed_form()
    legal = f'<p class="seed-legal">{T("This section is directed only at investment professionals and certified high-net-worth or sophisticated investors. I\'ECO does not currently manage third-party capital. Nothing on this page is an offer or solicitation to invest.")}</p>'
    parts = [
        ('The product', [T('VECTOR is the platform: market intelligence, risk control and a complete record of every decision, in one quantum-resistant environment.'), T('I\'ECO Capital is the fund that trades on it: global macro futures at the core, a research-led digital assets desk alongside, independently valued, audited and reported.')]),
        ('Why now', [T('Investors increasingly back managers who can show their discipline, not just describe it. VECTOR makes every decision evidenced and verifiable.'), T('Data encrypted today can be stored and decrypted later. NIST published its post-quantum standards in 2024 so that sensitive systems can move now; VECTOR is built around them from the start.')]),
        ('What we are looking for', [T('A small group of professional investors who back the strategy from day one, bring patience and relevant networks, and value evidence over promises.'), T('Seed capital builds the VECTOR software and launches I\'ECO Capital on an established, regulated fund platform with an independent administrator and auditor.')]),
        ('What seed partners receive', [T('Founding terms in I\'ECO Capital: preferential economics in recognition of an early commitment, set out in the offering documents.'), T('Priority access to capacity as the fund grows, an early look at the VECTOR software as it develops, and direct access to the team.'), T('The same independent, regular reporting as every investor, in the client portal.')]),
    ]
    sec = ''.join(f'<div class="sp-s"><span class="sp-n">{i + 1:02d}</span><div><h4>{T(t)}</h4>{"".join(f"<p>{x}</p>" for x in xs)}</div></div>' for i, (t, xs) in enumerate(parts))
    return f"""<section id="seed" class="vx-sec vx-sec--seed">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('Seed partners', True)}{h2('Backing VECTOR from day one', True)}</div>
<div class="sp vx-reveal">
<div class="sp-doc">
<div class="sp-top"><span class="sp-mark">VECTOR</span><span>{T('Seed partner brief')}</span><span class="sp-conf">{T('Confidential · professional investors only')}</span></div>
<blockquote class="sp-q">{T('Markets reward discipline more than prediction.')}</blockquote>
<p class="sp-lead">{T('VECTOR is built to make that discipline systematic: one environment where research, risk and records live together, and where each new market, data source and strategy plugs in without rebuilding what already works. We start with the most liquid markets in the world and expand step by step, only once each step is proven.')}</p>
<div class="sp-body">{sec}</div>
<div class="sp-sign"><div><b>I\'ECO Holdings</b><span>100 Bishopsgate, London</span></div><div class="sp-cta"><a class="vx-btn vx-btn--dark" href="#seed-form">{T('Register interest')}</a><a class="vx-btn vx-btn--outline" href="connect.html?for=seed#book">{T('Book a call')}</a></div></div>
</div>
<div class="sp-side" id="seed-form"><div class="sp-sh"><h3>{T('Register interest')}</h3><p>{T('For professional investors only. Every registration is read by the founding team.')}</p></div>{form}</div>
</div>
{legal}
</div>
</section>"""


def today():
    lock = '<svg viewBox="0 0 12 14"><path d="M3 6V4a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" stroke-width="1.3"/><rect x="1.5" y="6" width="9" height="7" rx="1.5" fill="currentColor"/></svg>'
    return f"""<div class="vo" aria-hidden="true">
<div class="vo-top"><span class="vo-logo"><i>V</i>VECTOR</span><span class="vo-nav"><b>{T('Today')}</b><span>{T('Trade')}</span><span>{T('Portfolio')}</span><span>{T('Team')}</span></span><span class="vo-sec">{lock}{T('Encrypted session')}</span></div>
<div class="vo-hi">{T('Tuesday 8 December')}<b>{T('Good morning. Here is the desk at a glance.')}</b></div>
<div class="vo-grid">
<div class="vo-z" data-z="0"><div class="vo-k">{T('Morning brief')}</div>
<div class="vo-news"><span>{T('Macro')}</span>{T('Central bank holds rates; guidance softer than expected')}<em>07:02</em></div>
<div class="vo-news"><span>{T('Calendar')}</span>{T('Inflation data due 13:30 UK time')}<em>07:15</em></div>
<div class="vo-news"><span>{T('Positioning')}</span>{T('Speculative length in euro futures is stretched')}<em>07:31</em></div>
<div class="vo-ai"><b>{T('Research summary')}</b>{T('Softer guidance meets stretched positioning. Four sources, each timestamped.')}</div></div>
<div class="vo-z" data-z="1"><div class="vo-k">{T('Risk today')}</div>
<div class="vo-ring"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="48" stroke="rgba(255,255,255,.08)" stroke-width="10" fill="none"/><circle class="vo-arc" cx="60" cy="60" r="48" stroke="#20CE88" stroke-width="10" fill="none" pathLength="100" stroke-dasharray="38 100" transform="rotate(-90 60 60)"/></svg><div><b>38%</b><span>{T('of today’s loss limit in use')}</span></div></div>
<div class="vo-lim"><span>{T('Per-trade limit')}</span><i style="--w: 46%"></i></div>
<div class="vo-lim"><span>{T('Portfolio limit')}</span><i style="--w: 61%"></i></div>
<div class="vo-lim"><span>{T('Correlated themes')}</span><i style="--w: 72%"></i></div>
<div class="vo-ok">{TICK}{T('All limits respected')}</div></div>
<div class="vo-z" data-z="2"><div class="vo-k">{T('Journal')}</div>
<div class="vo-log"><em>06:58</em><b>{T('View recorded')}</b>{T('Euro: pullback risk on softer guidance')}</div>
<div class="vo-log"><em>07:40</em><b>{T('Order checked')}</b>{T('Size set by volatility, four limits passed')}</div>
<div class="vo-log"><em>17:30</em><b>{T('Reconciled')}</b>{T('Positions and cash match the broker')}</div>
<div class="vo-ok">{TICK}{T('Record complete')}</div></div>
</div>
</div>"""
