"""VECTOR platform: the trading floor recreated, both desks, guided tour, explore points, and the
'how it works' pipeline beneath it."""
import math, random, json, html
from vx_common import T, A, eb, h2, TICK, CURSOR, money, num


# ------------------------------------------------------------------ price history for the two charts
def candles(seed, wp, n, last, pmin, pmax, X0=8, X1=772, YT=14, YB=286, vol=0.035, wick=0.022):
    random.seed(seed)

    def interp(t):
        for (a, pa), (b, pb) in zip(wp, wp[1:]):
            if a <= t <= b:
                f = (t - a) / (b - a)
                return math.exp(math.log(pa) + (math.log(pb) - math.log(pa)) * f)
    closes, noise = [], 0.0
    for t in range(n):
        noise = noise * 0.75 + random.gauss(0, vol)
        closes.append(interp(t) * math.exp(noise))
    closes[-1] = last
    Y = lambda p: YB - (p - pmin) / (pmax - pmin) * (YB - YT)
    cw = (X1 - X0) / n
    up, dn, vols, highs = [], [], [], []
    prev = closes[0] * 0.985
    for i, c in enumerate(closes):
        o = prev
        hi = max(o, c) * (1 + abs(random.gauss(0, wick)))
        lo = min(o, c) * (1 - abs(random.gauss(0, wick)))
        highs.append(hi)
        x = X0 + i * cw + cw / 2
        body = f'M{x:.1f} {Y(hi):.1f}V{Y(lo):.1f}M{x - cw * 0.32:.1f} {min(Y(o), Y(c)):.1f}h{cw * 0.64:.1f}v{max(abs(Y(o) - Y(c)), 0.8):.1f}h{-cw * 0.64:.1f}z'
        (up if c >= o else dn).append(body)
        v = (0.25 + abs(c - o) / o * 6 + random.random() * 0.3) * (1 + (i > n * 0.78) * 0.5)
        vols.append(f'M{x - cw * 0.3:.1f} 330V{330 - min(v * 9, 28):.1f}h{cw * 0.6:.1f}V330z')
        prev = c
    return closes, up, dn, vols, Y, cw, X0, X1, highs


def chart_svg(key, closes, up, dn, vols, Y, cw, X0, X1, highs, ticks, fmt, years, marks, last_label):
    """Candles in SVG; the news markers sit in an HTML layer above it, so they stay round and crisp at any
    size. Each marker stands on a thin stem directly above the high of the candle the event belongs to."""
    W, H = 840, 336
    grid = ''.join(f'<path d="M{X0} {Y(p):.1f}H{X1}"/>' for p in ticks)
    axis = ''.join(f'<text x="{X1 + 8}" y="{Y(p) + 4:.1f}">{fmt(p)}</text>' for p in ticks)
    yrs = ''.join(f'<text x="{X0 + (k * 52) * cw:.1f}" y="300">{2022 + k}</text>' for k in range(years))
    ly = Y(closes[-1])
    stems, dots = '', ''
    for i, t, date in marks:
        x = X0 + i * cw + cw / 2
        y0 = Y(highs[i]) - 3
        y1 = max(18, y0 - 30)
        stems += f'<path d="M{x:.1f} {y0:.1f}V{y1:.1f}"/>'
        dots += (f'<button type="button" class="vp-nm" tabindex="-1" data-tip="{A(t)}" data-date="{A(date)}" '
                 f'style="left: {x / W * 100:.3f}%; top: {y1 / H * 100:.3f}%"><i>N</i></button>')
    svg = (f'<svg class="vp-chart" data-chart="{key}" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">'
           f'<g class="vp-grid">{grid}</g><g class="vp-ax">{axis}{yrs}</g>'
           f'<g class="vp-cd"><path class="vp-up" d="{"".join(up)}"/><path class="vp-dn" d="{"".join(dn)}"/></g>'
           f'<g class="vp-vol">{"".join(vols)}</g>'
           f'<path class="vp-last" d="M{X0} {ly:.1f}H{X1}"/><rect x="{X1 + 2}" y="{ly - 9:.1f}" width="64" height="18" rx="2" class="vp-lastb"/>'
           f'<text x="{X1 + 34}" y="{ly + 4:.1f}" class="vp-lastt">{last_label}</text><g class="vp-stems">{stems}</g></svg>')
    return svg + f'<div class="vp-nms" data-chart="{key}">{dots}</div>'


# ------------------------------------------------------------------ positions, computed so every figure agrees
FUT = [  # symbol, name, side, size, entry, mark, stop, target, multiplier, decimals
    ('ES', 'S&P 500 E-mini', 'Long', 3, 6811.50, 6869.75, 6741.50, 6985.00, 50, 2),
    ('NQ', 'Nasdaq-100 E-mini', 'Long', 2, 25118.50, 25402.75, 24862.25, 25840.00, 20, 2),
    ('ZN', 'US 10-year note', 'Long', 6, 111.4375, 111.890625, 110.9375, 112.9375, 1000, 4),
    ('6E', 'Euro FX', 'Long', 3, 1.15495, 1.15870, 1.14900, 1.17400, 125000, 5),
    ('CL', 'WTI crude oil', 'Long', 3, 61.79, 63.17, 60.62, 65.30, 1000, 2),
    ('GC', 'Gold', 'Long', 2, 4183.7, 4241.3, 4128.4, 4335.0, 100, 1),
]
DIG = [
    ('BTC', 'Bitcoin perpetual', 'Long', 3.18, 47312.5, 49784.0, 46180.0, 52650.0, 1, 1),
    ('ETH', 'Ether perpetual', 'Long', 48.6, 1402.6, 1488.3, 1361.8, 1610.0, 1, 1),
    ('SOL', 'Solana perpetual', 'Short', 912, 64.92, 61.36, 67.45, 57.80, 1, 2),
    ('HYPE', 'Hyperliquid perpetual', 'Long', 1850, 55.418, 62.240, 51.960, 66.900, 1, 3),
    ('STRK', 'Starknet perpetual', 'Long', 1200461.9, 0.03110, 0.04228, 0.02000, 0.08917, 1, 5),
]


EXCH = {'ES': 'CME · Mar 27', 'NQ': 'CME · Mar 27', 'ZN': 'CBOT · Mar 27', '6E': 'CME · Mar 27', 'CL': 'NYMEX · Feb 27', 'GC': 'COMEX · Feb 27'}


def pos_rows(rows, desk):
    out, tot = [], 0.0
    for sym, name, side, size, e, m, st, tg, mult, d in rows:
        sg = 1 if side == 'Long' else -1
        pnl = (m - e) * size * mult * sg
        risk = abs(e - st) * size * mult
        r = pnl / risk
        ret = (m / e - 1) * sg * 100
        tot += pnl
        sz = (f'{size:,}' if isinstance(size, int) else (f'{size:,.1f}' if size > 1000 else f'{size:,.2f}'.rstrip('0').rstrip('.')))
        sz = sz + (' ' + T('contracts') if desk == 'fut' else '')
        out.append(f'<tr><td><span class="vp-pill">{T("Futures desk" if desk == "fut" else "Digital desk")}</span></td><td><b>{sym}</b> <small>{T(name)}{(' · ' + EXCH[sym]) if sym in EXCH else ''}</small></td>'
                   f'<td class="{"up" if side == "Long" else "down"}">{T(side)}</td><td>{sz}</td><td>{num(e, d)}</td><td>{num(m, d)}</td>'
                   f'<td class="{"up" if pnl >= 0 else "down"}">{money(pnl)}</td><td class="{"up" if ret >= 0 else "down"}">{"+" if ret >= 0 else "−"}{abs(ret):.2f}%</td>'
                   f'<td class="{"up" if r >= 0 else "down"}">{"+" if r >= 0 else "−"}{abs(r):.2f}R</td><td>{num(st, d)}</td><td>{num(tg, d)}</td></tr>')
    return ''.join(out), tot


def build():
    # charts
    es = candles(11, [(0, 4790), (40, 3600), (52, 3840), (80, 4400), (104, 4780), (130, 5600), (156, 6050), (166, 5100), (182, 6200), (208, 6750), (230, 6550), (250, 6980), (258, 6720), (260, 6869.75)], 261, 6869.75, 3000, 7400, vol=0.018, wick=0.010)
    bt = candles(7, [(0, 47000), (24, 20000), (50, 16800), (76, 30000), (102, 42000), (114, 70000), (135, 56000), (152, 98000), (158, 104000), (172, 80000), (184, 117000), (196, 123000), (206, 108000), (220, 72000), (236, 66000), (246, 86000), (252, 80000), (258, 62000), (260, 49800)], 261, 49784, 0, 140000)
    es_svg = chart_svg('fut', *es, list(range(3500, 7001, 500)), lambda p: f'{p:,}', 5,
                       [(11, 'The Fed starts raising rates', 'Mar 2022'), (40, 'US inflation peaks; equities find their low', 'Oct 2022'), (62, 'US regional bank failures', 'Mar 2023'),
                        (140, 'The Fed cuts by 50bp, its first cut since 2020', 'Sep 2024'), (166, 'Tariff shock; equities fall sharply', 'Apr 2025'), (256, 'US CPI 2.7% against 2.9% expected', 'Dec 2026')], '6,869.75')
    bt_svg = chart_svg('dig', *bt, list(range(20000, 140001, 20000)), lambda p: f'{p // 1000:.0f}k', 5,
                       [(19, 'A stablecoin collapses; crypto lenders fail', 'May 2022'), (45, 'A major exchange collapses; bitcoin near its low', 'Nov 2022'), (105, 'US spot bitcoin ETFs approved', 'Jan 2024'),
                        (149, 'US election; bitcoin passes $90,000', 'Nov 2024'), (196, 'A new record high above $120,000', 'Oct 2025'), (256, 'Funding turns negative across venues', 'Dec 2026')], '49,784')
    fut_rows, fut_tot = pos_rows(FUT, 'fut')
    dig_rows, dig_tot = pos_rows(DIG, 'dig')
    tick_f = [('ES', '6,869.75', '+0.84%', 1), ('NQ', '25,402.75', '+1.13%', 1), ('ZN', '111.890', '+0.21%', 1), ('6E', '1.15870', '+0.32%', 1), ('CL', '63.17', '+1.46%', 1), ('GC', '4,241.3', '+0.38%', 1)]
    tick_d = [('BTC', '49,784.0', '+4.46%', 1), ('ETH', '1,488.3', '+3.76%', 1), ('SOL', '61.36', '−2.29%', 0), ('HYPE', '62.240', '+4.62%', 1), ('STRK', '0.04228', '+6.12%', 1), ('ETH/BTC', '0.02990', '−0.66%', 0)]
    tk = lambda L, cls: ''.join(f'<span class="vp-tk {cls}{" on" if i == 0 else ""}"><b>{a}</b><em>{b}</em><i class="{"up" if u else "down"}">{c}</i></span>' for i, (a, b, c, u) in enumerate(L))

    # intelligence pane
    wire = [
        (96, 'Macro', 'US CPI 2.7% against 2.9% expected; core prices soften for a third month', '13:30', ['ZN long', '6E long']),
        (88, 'Central banks', 'Fed minutes: several members see room for cuts in the first half', '19:00', ['ES long', 'NQ long']),
        (81, 'Energy', 'OPEC+ extends voluntary cuts into the second quarter', '11:42', ['CL long']),
        (74, 'Positioning', 'Speculative euro length near a two-year high', '08:15', ['6E long']),
        (63, 'Digital', 'Perpetual funding resets after leverage flush', '07:31', ['BTC long', 'SOL short']),
    ]
    wire_html = ''.join(f'<div class="vi-w{" vi-w--top" if i == 0 else ""}"><span class="vi-score" style="--s: {s}%"><b>{s}</b></span><div><div class="vi-wt"><em>{T(tag)}</em>{T(t)}</div>'
                        f'<div class="vi-wa">{"".join(f"<span>{T(x)}</span>" for x in aff)}<i>{tm}</i></div></div></div>' for i, (s, tag, t, tm, aff) in enumerate(wire))
    cal = [('13:30', 'US CPI y/y', '2.9%', '2.7%', 'pos'), ('15:00', 'ECB Lagarde speaks', '', '', ''), ('19:00', 'FOMC minutes', '', '', ''), ('00:50', 'Japan GDP q/q', '0.3%', '', '')]
    cal_html = ''.join(f'<div class="vi-c"><em>{a}</em><span>{T(b)}</span><i>{c}</i><b class="{e}">{d or T("Due")}</b></div>' for a, b, c, d, e in cal)
    posn = [('S&P 500', 64), ('US 10-year', -38), ('Euro', 81), ('Crude oil', 22), ('Gold', 47)]
    posn_html = ''.join(f'<div class="vi-p"><span>{T(a)}</span><i class="{"neg" if v < 0 else ""}" style="--w: {abs(v) / 2}%"></i><b>{v:+d}</b></div>' for a, v in posn)
    intel = f"""<div class="vp-pane vp-pane--intel" data-pane="intel">
<div class="vp-ph"><b>{T('Intelligence')}</b><span>{T('Overnight brief, a ranked wire and the calendar, for both desks')}</span></div>
<div class="vi-grid">
<div class="vp-card vi-brief" data-hs="brief"><div class="vp-ck">{T('Overnight brief')} <em>{T('Generated 06:00 UTC · 14 sources')}</em></div>
<p class="vi-sum">{T('Softer US inflation and dovish Fed minutes point to lower yields and a weaker dollar. Positioning in the euro is stretched, so the move may fade. Oil is supported by extended OPEC+ cuts.')}</p>
<ul class="vi-chg"><li><b>{T('Rates')}</b>{T('Two-year yield −9bp; curve steeper')}</li><li><b>{T('FX')}</b>{T('Dollar index −0.4%; euro at resistance')}</li><li><b>{T('Equities')}</b>{T('Futures +0.8%; breadth improving')}</li><li><b>{T('Digital')}</b>{T('Funding negative; open interest −33%')}</li></ul>
<div class="vi-src"><span>{T('Sources linked')}</span><span>{T('Timestamped')}</span><span>{T('Read-only: no orders')}</span></div></div>
<div class="vp-card vi-wire" data-hs="wire"><div class="vp-ck">{T('Wire, ranked by relevance to open positions')}</div>{wire_html}</div>
<div class="vi-side"><div class="vp-card" data-hs="cal"><div class="vp-ck">{T('Calendar and surprises')}</div><div class="vi-ch"><em>{T('UTC')}</em><span>{T('Event')}</span><i>{T('Cons.')}</i><b>{T('Actual')}</b></div>{cal_html}</div>
<div class="vp-card" data-hs="posn"><div class="vp-ck">{T('Speculative positioning, z-score')}</div>{posn_html}</div></div>
</div></div>"""

    expo = [('Equity index futures', 27), ('Government bond futures', 21), ('Currencies', 13), ('Energy', 11), ('Precious metals', 9), ('Digital assets', 7)]
    corr_l = ['EQ', 'RT', 'FX', 'EN', 'MT', 'DA']
    corr = [[1, -.35, .2, .45, .1, .55], [-.35, 1, -.1, -.2, .25, -.15], [.2, -.1, 1, .05, -.3, .12], [.45, -.2, .05, 1, .15, .3], [.1, .25, -.3, .15, 1, .08], [.55, -.15, .12, .3, .08, 1]]
    cc = lambda v: f'rgba(32,206,136,{0.08 + v * 0.55:.2f})' if v >= 0 else f'rgba(224,133,122,{0.08 - v * 0.7:.2f})'
    heat = ''.join(f'<span>{corr_l[r]}</span>' + ''.join(f'<i style="background: {cc(corr[r][c])}">{"1.00" if r == c else f"{corr[r][c]:+.2f}"}</i>' for c in range(6)) for r in range(6))
    port = f"""<div class="vp-pane vp-pane--port" data-pane="portfolio">
<div class="vp-ph"><b>{T('Portfolio')}</b><span>{T('Both desks, measured against limits set before the trade')}</span></div>
<div class="vp-pk"><div><span>{T('Futures desk, open P&L')}</span><b class="up">{money(fut_tot)}</b></div><div><span>{T('Digital desk, open P&L')}</span><b class="up">{money(dig_tot)}</b></div><div><span>{T('Gross exposure')}</span><b>88%</b><em>{T('of a 150% cap')}</em></div><div><span>{T('Daily loss limit in use')}</span><b>31%</b><em>{T('of 2.0%')}</em></div></div>
<div class="vp-pgrid">
<div class="vp-card"><div class="vp-ck">{T('Exposure by asset class')}</div>{''.join(f'<div class="vp-ex"><span>{T(a)}</span><i style="--w: {v * 3.2}%"></i><b>{v}%</b></div>' for a, v in expo)}</div>
<div class="vp-card"><div class="vp-ck">{T('Risk budget')}</div>
<div class="vp-gg"><span>{T('Daily loss limit in use')}</span><i style="--w: 31%"></i><b>31%</b></div>
<div class="vp-gg"><span>{T('Drawdown room used')}</span><i style="--w: 18%"></i><b>18%</b></div>
<div class="vp-gg"><span>{T('Correlated-theme cap used')}</span><i style="--w: 69%"></i><b>69%</b></div>
<div class="vp-gg"><span>{T('Largest single position')}</span><i style="--w: 44%"></i><b>44%</b></div></div>
<div class="vp-card vp-card--heat"><div class="vp-ck">{T('Correlation, 60 days')}</div><div class="vp-heat"><span></span>{''.join(f'<span>{l}</span>' for l in corr_l)}{heat}</div></div>
</div></div>"""

    team = [('Macro research', 'CPI below consensus. Bond long is working; trail the stop to 111-16.', '19:41'),
            ('Futures desk', 'ES long sized by volatility: 3 contracts, stop 6,741.50. Thesis logged.', '19:47'),
            ('Risk', 'Daily loss limit 31% in use. Correlated-theme cap at 69%. No breaches.', '19:50'),
            ('Digital desk', 'Funding reset after the flush. Small BTC add proposed, inside limits.', '19:52'),
            ('Journal', 'All fills reconciled against the broker at 17:30 UTC.', '19:53')]
    D = lambda f, d: f'<span class="d-fut">{f}</span><span class="d-dig">{d}</span>'
    answer = T('US CPI came in at 2.7% against 2.9% expected, and the Fed minutes leaned towards cuts. Two-year yields fell 9bp and the dollar weakened. For the futures desk, the bond and euro longs both benefit, but euro positioning is stretched, so the move may fade. The daily loss limit is 31% in use, so a new position must fit what remains.')
    app = f"""<div class="vp-app" data-desk="fut" aria-hidden="true">
<div class="vp-top">
<span class="vp-logo"><svg viewBox="0 0 16 14"><path d="M1 1 8 13 15 1" fill="none" stroke="#20CE88" stroke-width="2.2"/></svg>VECTOR</span>
<span class="vp-seg" data-hs="desk"><span data-d="fut" class="on">{T('Futures')}</span><span data-d="dig">{T('Digital assets')}</span></span>
<nav class="vp-nav" data-hs="nav"><span data-v="today">{T('Today')}</span><span data-v="trade" class="on">{T('Trade')}</span><span data-v="intel" data-hs="intelnav">{T('Intelligence')}</span><span data-v="portfolio">{T('Portfolio')}</span><span data-v="teamv">{T('Team')}</span></nav>
<span class="vp-feed" data-hs="feed"><i></i>{T('Feeds connected')}</span>
<span class="vp-search" data-hs="search"><svg viewBox="0 0 14 14"><circle cx="6" cy="6" r="4.3" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="m9.3 9.3 3.2 3.2" stroke="currentColor" stroke-width="1.4"/></svg><kbd>⌘K</kbd></span>
<span class="vp-ask" data-hs="ask"><svg viewBox="0 0 14 14"><path d="M7 1.5 8.4 5.6 12.5 7 8.4 8.4 7 12.5 5.6 8.4 1.5 7 5.6 5.6Z" fill="currentColor"/></svg>{T('Ask VECTOR')}</span>
<span class="vp-sec" data-hs="secure"><svg viewBox="0 0 12 14"><path d="M3 6V4a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" stroke-width="1.3"/><rect x="1.5" y="6" width="9" height="7" rx="1.5" fill="currentColor"/></svg>PQ</span>
<span class="vp-av">AK</span>
</div>
<div class="vp-strip"><span class="vp-acct">{D(T('Futures desk'), T('Digital desk'))}</span><div class="vp-ticks" data-hs="ticker">{tk(tick_f, 'd-fut')}{tk(tick_d, 'd-dig')}</div><span class="vp-views"><span>{T('Desk')}</span><span class="on">{T('Chart focus')}</span><span>{T('Wire triage')}</span></span><span class="vp-lock" data-hs="lock"><svg viewBox="0 0 12 14"><path d="M3 6V4a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" stroke-width="1.3"/><rect x="1.5" y="6" width="9" height="7" rx="1.5" fill="currentColor"/></svg>{T('Lock')}</span></div>
<div class="vp-body">
<div class="vp-main">
<div class="vp-pane vp-pane--chart on" data-pane="trade">
<div class="vp-chead"><b>{D('ES <small>' + T('S&P 500 E-mini · Mar 27') + '</small>', 'BTC <small>' + T('Bitcoin perpetual') + '</small>')}</b><span class="vp-tf" data-hs="tf"><span>1m</span><span>5m</span><span>15m</span><span>1h</span><span>4h</span><span>1D</span><span class="on">1W</span></span><span class="vp-layers" data-hs="layers"><em>{T('Layers')}</em><span data-l="news">{T('News')}</span><span data-l="fills" class="on">{T('Fills')}</span><span data-l="team">{T('Team')}</span><span data-l="agents">{T('Agents')}</span><span data-l="pos" class="on">{T('Positions')}</span></span></div>
<div class="vp-ohlc">{D('ES <i class="up">O 6,812.25 &nbsp;H 6,884.50 &nbsp;L 6,798.00 &nbsp;C 6,869.75 &nbsp;+0.84%</i>', 'BTC <i class="up">O 47,305.0 &nbsp;H 51,039.0 &nbsp;L 46,810.0 &nbsp;C 49,784.0 &nbsp;+5.24%</i>')}</div>
<div class="vp-cwrap" data-hs="chart">{es_svg}{bt_svg}<div class="vp-tip" role="presentation"></div></div>
</div>
{intel}
{port}
<div class="vp-acc">
<div class="vp-atabs"><b>{T('Account')}</b><span data-t="pos" class="on" data-hs="positions">{T('Positions')}</span><span data-t="orders">{T('Orders')}</span><span data-t="fills">{T('Fills')}</span><span data-t="team">{T('Team')}</span><span class="vp-tot">{T('Open P&L')} <b class="up d-fut">{money(fut_tot)}</b><b class="up d-dig">{money(dig_tot)}</b></span></div>
<div class="vp-at on" data-t="pos"><table><thead><tr><th>{T('Desk')}</th><th>{T('Instrument')}</th><th>{T('Side')}</th><th>{T('Size')}</th><th>{T('Entry')}</th><th>{T('Mark')}</th><th>{T('Open P&L')}</th><th>{T('Move')}</th><th data-hs="r">R</th><th>{T('Stop')}</th><th>{T('Target')}</th></tr></thead>
<tbody class="d-fut">{fut_rows}</tbody><tbody class="d-dig">{dig_rows}</tbody></table></div>
<div class="vp-at" data-t="team">{''.join(f'<div class="vp-note"><b>{T(a)}</b><span>{T(b)}</span><em>{c}</em></div>' for a, b, c in team)}</div>
</div>
</div>
<aside class="vp-ticket" data-hs="ticket">
<div class="vp-th"><b>{T('Ticket')}</b><span>{D('ES', 'BTC')}</span><em>{D('6,869.75', '49,783.5')}</em></div>
<div class="vp-side" data-hs="side"><span class="vp-long">{T('Long')}</span><span class="vp-short">{T('Short')}</span></div>
<div class="vp-row"><span>{T('Bracket: target / stop')}</span><div class="vp-br" data-hs="bracket"><span>1% / 0.5%</span><span>2% / 1%</span><span>4.5% / 1.5%</span></div></div>
<div class="vp-row" data-hs="size"><span>{D(T('Size, set by volatility'), T('Leverage'))} <b class="vp-levv">{D('3', '3x')}</b></span><div class="vp-slide"><i class="vp-fill"></i><i class="vp-knob"></i></div><small>{D(T('Maximum 4 contracts at today’s volatility'), T('Desk maximum 3x, whatever the venue allows'))}</small></div>
<div class="vp-row"><span>{T('Thesis')}</span><div class="vp-thesis" data-hs="thesis" data-ph="{A('One line, goes in the journal')}"></div></div>
<div class="vp-risk" data-hs="risk"><div class="vp-rh"><b>{T('Risk preview')}</b><span>{T('Live')}</span></div>
<div class="vp-rr"><span>{T('Daily room')}</span><b>$16,482.30</b><i style="--w: 69%"></i></div>
<div class="vp-rr"><span>{T('Drawdown room')}</span><b>$27,915.64</b><i style="--w: 82%"></i></div>
<ul class="vp-checks" data-hs="checks"><li>{T('Per-trade limit')}</li><li>{T('Position cap')}</li><li>{T('Correlated themes')}</li><li>{T('Liquidity')}</li></ul></div>
<div class="vp-sum"><div><span>{T('Entry')}</span><b>{D('6,869.75', '49,785.5')}</b></div><div><span>{T('Size')}</span><b class="vp-qty">{D('2', '0.2009')}</b></div><div><span>{T('Notional')}</span><b>{D('$687,075', '$10,002')}</b></div><div><span>{T('Risk at stop')}</span><b class="vp-ras" data-empty="{A(T('Not set'))}">{T('Not set')}</b></div></div>
<span class="vp-go" data-hs="review">{T('Review order')}</span>
</aside>
</div>
<div class="vp-foot"><span class="vp-fh"><i></i>{T('14 feeds healthy')}</span><span class="vp-mine"><span class="on">{T('Mine')}</span><span>{T('Shared')}</span></span><span>{T('Latency')} 38 ms</span><span class="vp-clock">UTC <b data-tz="UTC">19:53:22</b> &nbsp; {T('London')} <b data-tz="Europe/London">19:53:22</b> &nbsp; {T('New York')} <b data-tz="America/New_York">14:53:22</b></span></div>
<div class="vp-drawer"><div class="vp-dh"><b><svg viewBox="0 0 14 14"><path d="M7 1.5 8.4 5.6 12.5 7 8.4 8.4 7 12.5 5.6 8.4 1.5 7 5.6 5.6Z" fill="currentColor"/></svg>{T('Ask VECTOR')}</b><span class="vp-x">×</span></div>
<div class="vp-msgs"><div class="vp-q" data-text="{A('What moved rates today, and what does it mean for the futures desk?')}"></div>
<div class="vp-think"><i></i><i></i><i></i>{T('Reading 14 sources')}</div>
<div class="vp-a" data-text="{html.escape(answer, quote=True)}"></div>
<div class="vp-src"><span>{T('BLS: CPI release')}</span><span>{T('FOMC minutes')}</span><span>{T('Treasury curve')}</span><span>{T('CFTC positioning')}</span></div>
</div>
<div class="vp-comp" data-hs="askbox"><div class="vp-in" data-ph="{A('Ask about markets, positions or risk')}"></div><span class="vp-send" aria-hidden="true"><svg viewBox="0 0 14 14"><path d="M2 7h9M7.5 3.5 11 7l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span></div>
<div class="vp-disc">{T('Research only. VECTOR informs the desk; it never sizes a position or places an order.')}</div></div>
<div class="vp-toast">{TICK}{T('Order passed four risk checks and was logged to the journal')}</div>
{CURSOR}
</div>"""

    HS = [
        ('desk', 'Desk switch', 'Moves the whole screen between the two desks: futures (equity indices, bonds, currencies, energy, metals) and digital assets.', 'Each desk keeps its own capital, limits and record.'),
        ('nav', 'Workspaces', 'Today, Trade, Intelligence, Portfolio and Team: the five views a desk uses through the day.', 'One click from research to risk to record.'),
        ('intelnav', 'Intelligence', 'The research layer: an overnight brief, a wire ranked by relevance to open positions, the calendar and positioning.', 'Shared by both desks, so everyone starts from the same evidence.'),
        ('feed', 'Feed health', 'Every data feed is monitored. If one fails, the desk sees it here before it can affect a decision.', 'Decisions are never made on stale prices.'),
        ('search', 'Command search', 'Find any market, position, note or document by typing. Keyboard first, built for speed.', 'Press ⌘K from anywhere.'),
        ('ask', 'Ask VECTOR', 'A research question in plain language, answered with sources and timestamps in seconds.', 'It informs the desk; it never places an order.'),
        ('secure', 'Post-quantum security', 'The session is protected with encryption designed around the NIST post-quantum standards published in 2024.', 'Built so client data stays protected as computing power advances.'),
        ('ticker', 'Market strip', 'Live prices for the markets each desk trades. Choose one and the chart, ticket and research all follow it.', 'Futures and digital assets each have their own strip.'),
        ('lock', 'Lock', 'The emergency stop. One action halts the desk instantly.', 'Part of the risk framework, tested regularly.'),
        ('tf', 'Timeframes', 'From one minute to one week, to read the trend and the detail on the same chart.', 'The desk decides on daily structure and executes intraday.'),
        ('layers', 'Chart layers', 'News, fills, team notes and agent ideas drawn on the price itself.', 'Every decision can be read in its context, afterwards too.'),
        ('chart', 'Price chart', 'Each candle shows one week’s open, high, low and close; volume sits underneath.', 'Select a yellow marker to see the news at that moment.'),
        ('positions', 'Positions', 'Every open position with its entry, live mark, open profit or loss, stop and target.', 'Nothing is open without a stop.'),
        ('r', 'R multiple', 'Profit or loss measured in units of the risk taken. +1.50R means 1.5 times the amount at risk.', 'It makes results comparable across very different markets.'),
        ('ticket', 'Order ticket', 'Where an order is prepared. It cannot be reviewed until the side, bracket, size and thesis are complete.', 'Discipline is built into the form itself.'),
        ('bracket', 'Bracket', 'The target and the stop, set before entry, as a percentage move.', 'The exit plan exists before the trade does.'),
        ('size', 'Sizing', 'Size is set by volatility: calmer markets allow more, volatile markets less. Futures show contracts, digital assets show leverage, capped at 3x.', 'Judgement chooses the direction; the rules decide how much.'),
        ('thesis', 'Thesis', 'One line explaining why. It is saved to the journal with the order.', 'Every decision can be reviewed against its reasoning.'),
        ('risk', 'Risk preview', 'The room left today, the drawdown room and the limits this order must pass.', 'Shown before anything is sent, every time.'),
        ('checks', 'Pre-trade checks', 'Per-trade limit, position cap, correlated themes and liquidity, checked automatically.', 'A failed check blocks the order.'),
        ('review', 'Review order', 'Sends the order for review once every check has passed. AI never presses this button.', 'People decide; the platform enforces.'),
        ('brief', 'Overnight brief', 'An AI summary of what changed while the desk was away, with every source linked.', 'Read in a minute, checked in two.'),
        ('wire', 'Ranked wire', 'News scored by relevance to the positions the desks hold, so the most important item is always on top.', 'Each item shows which positions it affects.'),
        ('cal', 'Calendar and surprises', 'Scheduled releases with consensus and actual figures. Surprises are highlighted.', 'Markets move on surprises, not on the numbers alone.'),
        ('posn', 'Positioning', 'How crowded each market is, as a z-score of speculative positions.', 'Crowded trades can reverse sharply.'),
    ]
    hs_json = html.escape(json.dumps([{'id': a, 't': T(b), 'd': T(c), 'w': T(d)} for a, b, c, d in HS], ensure_ascii=False), quote=True)
    CH = [
        ('Futures desk', 'The futures desk opens on the S&P 500 E-mini, five years of weekly candles with volume underneath. Each yellow marker is a news event placed on the candle where it happened: the first rate rise in 2022, the regional bank failures, the 2025 tariff shock and this week’s inflation data. Select one to read what moved the market.'),
        ('Intelligence', 'The research layer every morning starts from. An overnight brief sums up what changed, the wire ranks each story by how much it matters to the positions already open, and the calendar shows where data came in above or below expectations.'),
        ('Ask VECTOR', 'A question typed in plain language. VECTOR reads its sources, then answers with each one linked and timestamped, so the desk can check every statement. It is research only: it never sizes a position or places an order.'),
        ('Build the order', 'An order starts with a direction, a target and a stop. Size is then set by volatility, the thesis is written in one line, and four automatic checks must pass before the order can go for review.'),
        ('Digital desk', 'One switch moves the whole screen to the digital assets desk: bitcoin, ether and other perpetual futures, with their own capital, limits and record, kept fully separate from the futures desk.'),
        ('Portfolio', 'Both desks in one view: open profit and loss, exposure by asset class, how much of the risk budget is in use and how the markets move together, all measured against limits set before any trade.'),
        ('Team and record', 'Research, risk and both desks write to one shared record. Every note, order and fill is kept with its reasoning and reconciled with the broker each day, which is what makes the track record verifiable.'),
    ]
    caps = html.escape('|'.join(T(b) for _, b in CH), quote=True)
    chapters = ''.join(f'<li><button type="button" data-ch="{i}"><span class="tour-n">{i + 1}</span><span class="tour-l">{T(a)}</span><i></i></button></li>' for i, (a, _) in enumerate(CH))

    PIPE = [
        ('Ingest', '<path d="M4 7h16M4 12h16M4 17h10"/>', ['Exchange and broker market data', 'News wires and central bank statements', 'Calendars, options and futures positioning', 'On-chain flows and funding rates']),
        ('Normalise', '<circle cx="12" cy="12" r="8"/><path d="M12 7v5l3 2"/>', ['One clock: every item timestamped in UTC', 'Duplicates merged, sources kept', 'Instruments mapped across venues']),
        ('Research', '<path d="M12 3 14 9.5 20.5 12 14 14.5 12 21 10 14.5 3.5 12 10 9.5Z"/>', ['AI agents summarise and rank by relevance', 'Every statement linked to its source', 'Ask VECTOR answers in plain language']),
        ('Decide', '<path d="M5 12.5 10 17 19 7"/>', ['The desk chooses the direction', 'A thesis, a stop and a target before entry', 'AI never sizes or places an order']),
        ('Control', '<path d="M12 3 19 6v6c0 4.4-3 7.6-7 9-4-1.4-7-4.6-7-9V6Z"/>', ['Size set by volatility', 'Per-trade, portfolio and theme limits', 'Daily loss limits and circuit breakers']),
        ('Record', '<path d="M6 3h9l3 3v15H6z"/><path d="M9 11h6M9 15h6"/>', ['Orders sent to the broker', 'Journal entry with the reasoning', 'Daily reconciliation against the broker']),
    ]
    pipe = ''.join(f'<li class="pp-n" style="--i: {i}"><span class="pp-ic"><svg viewBox="0 0 24 24" aria-hidden="true">{ic}</svg></span><span class="pp-k">{i + 1:02d}</span><b>{T(t)}</b><ul>{"".join(f"<li>{T(x)}</li>" for x in xs)}</ul></li>' for i, (t, ic, xs) in enumerate(PIPE))

    return f"""<section id="platform" class="vx-sec vx-sec--stage">
<div class="vx-in">
<div class="pf-head">{eb('The platform', True)}<h2 class="vx-h2 pf-title" style="color: #FFFFFF"><span>{T('One screen.')}</span> <span>{T('Every decision,')}</span> <span>{T('evidenced.')}</span></h2>
<p class="vx-p vx-p--dark pf-lead">{T('VECTOR is the platform I\'ECO Capital trades on. Market intelligence, risk control and a complete record of every decision live in one secure environment, for both desks. Watch the tour, or switch to Explore and select any point on the screen.')}</p></div>
<div class="tour tour--vp" data-tour="vp" data-hs="{hs_json}">
<div class="tour-bar"><div class="tour-modes" role="group" aria-label="{A('Viewing mode')}"><button type="button" data-mode="tour" aria-pressed="true">{T('Guided tour')}</button><button type="button" data-mode="explore" aria-pressed="false">{T('Explore')}<span class="tour-badge">{len(HS)}</span></button></div><button type="button" class="tour-play" aria-label="{A('Pause the tour')}"><span></span></button></div>
<div class="tour-stage"><span class="pf-glow" aria-hidden="true"></span><div class="tour-scale">{app}</div><div class="tour-hs"></div><div class="tour-pop" role="dialog" aria-live="polite" hidden><b></b><p></p><p class="tour-why"></p><button type="button" aria-label="{A('Close')}">×</button></div></div>
<ol class="tour-ch tour-ch--7">{chapters}</ol>
<p class="tour-cap" aria-live="polite" data-caps="{caps}" data-explore="{A('Select any highlighted point on the screen to see what it is and why it matters.')}">{T(CH[0][1])}</p>
</div>
<p class="vx-note vx-note--dark">{T('An illustrative recreation of the VECTOR interface. Prices, positions and notes are examples, not live data or results.')}</p>
<div class="pp">
<div class="pp-head"><h3>{T('From signal to record')}</h3><p>{T('Every decision on VECTOR passes through the same six stages, inside one encrypted environment. Nothing reaches the market without a thesis, a stop and four risk checks, and nothing leaves the record.')}</p></div>
<div class="pp-wrap"><svg class="pp-line" viewBox="0 0 1000 8" preserveAspectRatio="none" aria-hidden="true"><path d="M0 4H1000"/><circle class="pp-dot" r="4" cy="4"/></svg><ol class="pp-l">{pipe}</ol></div>
<div class="pp-sec"><svg viewBox="0 0 12 14" aria-hidden="true"><path d="M3 6V4a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" stroke-width="1.3"/><rect x="1.5" y="6" width="9" height="7" rx="1.5" fill="currentColor"/></svg>{T('Encrypted end to end, designed around the NIST post-quantum standards (FIPS 203 to 205, published 2024)')}</div>
</div>
</div>
</section>"""
