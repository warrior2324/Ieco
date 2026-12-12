"""I'ECO Capital drawn as an exploded architectural axonometric (fifth edition, 12 Dec 2026).

Seven see-through levels, one job each, stacked from the custody vault to the board room. The outside
world stands to the left, each party level with the floor it deals with; the names of the floors run
down the right. Four readings share the one drawing: the building itself, and three lines through it
(capital, oversight, information), each drawn along the front gallery of the floors it visits.

Geometry: a 2:1-ish dimetric projection. Floor f has its back corner at (OX, base(f)); x runs down to
the right, y down to the left, z up. Everything is generated, so nothing is positioned by eye."""
import math
from vx_common import T, A, eb, h2

AX, AY, AZ = 30.0, 7.6, 23.0
OX, TOP, GAP = 560.0, 150.0, 126.0
W, D, NF = 10.0, 8.0, 7
VW, VH = 1200, 1066
GOLD, SILVER, GREEN = '#D8B66A', '#AFC0C9', '#20CE88'
RX, GY = 0.7, 7.4          # the riser, and the front gallery the lines run along
NODE_X = 262.0             # right edge of the outside-world column
YO = 0.45                  # furniture sits this far forward of where it is written, to balance the floor


def base(f):
    return TOP + (NF - 1 - f) * GAP


def P(x, y, f, z=0.0):
    return (OX + (x - y) * AX, base(f) + (x + y) * AY - z * AZ)


def pt(p):
    return f'{p[0]:.1f},{p[1]:.1f}'


def poly(points, cls):
    return f'<polygon class="{cls}" points="{" ".join(pt(p) for p in points)}"/>'


def box(x, y, f, dx, dy, dz, z=0.0, cls=''):
    """A box standing on floor f: top, the face towards the front-left, the face towards the front-right."""
    y += YO
    top = [P(x, y, f, z + dz), P(x + dx, y, f, z + dz), P(x + dx, y + dy, f, z + dz), P(x, y + dy, f, z + dz)]
    lf = [P(x, y + dy, f, z + dz), P(x + dx, y + dy, f, z + dz), P(x + dx, y + dy, f, z), P(x, y + dy, f, z)]
    rf = [P(x + dx, y, f, z + dz), P(x + dx, y + dy, f, z + dz), P(x + dx, y + dy, f, z), P(x + dx, y, f, z)]
    return (x + y + dx + dy + z * 0.01, f'<g class="ax-b {cls}">{poly(lf, "l")}{poly(rf, "r")}{poly(top, "t")}</g>')


def desk(x, y, f):
    """A desk with two screens facing the front-left."""
    return [box(x, y, f, 2.0, 0.9, 0.45), box(x + 0.22, y + 0.2, f, 0.68, 0.07, 0.5, 0.45, 'ax-b--scr'), box(x + 1.1, y + 0.2, f, 0.68, 0.07, 0.5, 0.45, 'ax-b--scr')]


def furniture(f):
    """What stands on each floor. Everything keeps clear of the front gallery (y above 6.3)."""
    o, extra = [], ''
    if f == 6:      # board room: one long table, ten chairs
        o.append(box(2.6, 2.3, f, 5.0, 1.6, 0.45, cls='ax-b--key'))
        for cx in (3.0, 4.25, 5.5, 6.75):
            o.append(box(cx, 1.45, f, 0.5, 0.5, 0.55)); o.append(box(cx, 4.25, f, 0.5, 0.5, 0.55))
        o.append(box(1.75, 2.85, f, 0.5, 0.5, 0.55)); o.append(box(7.95, 2.85, f, 0.5, 0.5, 0.55))
    elif f == 5:    # risk: a control wall, four limit gauges, a gate every order passes
        o.append(box(1.2, 0.9, f, 7.4, 0.3, 1.5))
        for i, h in enumerate((0.55, 0.95, 0.7, 1.2)):
            o.append(box(1.9 + i * 1.6, 2.3, f, 0.7, 0.7, h, cls='ax-b--key'))
        o += [box(3.3, 5.3, f, 0.22, 0.22, 1.3), box(6.1, 5.3, f, 0.22, 0.22, 1.3), box(3.3, 5.3, f, 3.02, 0.22, 0.16, 1.3, 'ax-b--key')]
    elif f == 4:    # trading floor: six desks
        for dy in (1.1, 3.7):
            for dx in (1.3, 4.1, 6.9):
                o += desk(dx, dy, f)
    elif f == 3:    # intelligence desk: a globe, four research desks
        o.append(box(4.4, 2.5, f, 1.2, 1.2, 0.35, cls='ax-b--key'))
        for dx, dy in ((1.2, 0.9), (6.9, 0.9), (1.2, 4.5), (6.9, 4.5)):
            o += desk(dx, dy, f)
        gx, gy = P(5.0, 3.1 + YO, f, 1.42)
        extra = (f'<g class="ax-globe"><circle cx="{gx:.1f}" cy="{gy:.1f}" r="21"/><ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="21" ry="7.5"/>'
                 f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="9" ry="21"/><path d="M{gx - 21:.1f} {gy:.1f}H{gx + 21:.1f}"/></g>')
    elif f == 2:    # VECTOR: two rows of racks
        for dy in (0.9, 3.5):
            for i in range(5):
                o.append(box(1.2 + i * 1.6, dy, f, 1.0, 1.3, 1.5, cls='ax-b--rack'))
                lx, ly = P(1.2 + i * 1.6 + 1.0, dy + 0.65 + YO, f, 1.15)
                extra += f'<circle class="ax-led" cx="{lx:.1f}" cy="{ly:.1f}" r="2.2" style="--k: {i}"/>'
    elif f == 1:    # partner floor: reception, documents, the portal screen
        o.append(box(3.3, 2.5, f, 3.6, 0.9, 0.6, cls='ax-b--key'))
        for i, h in enumerate((0.3, 0.55, 0.4)):
            o.append(box(1.2 + i * 1.15, 0.9, f, 0.85, 0.65, h))
        o += [box(7.3, 1.1, f, 1.7, 0.09, 1.05, 0.25, 'ax-b--scr'), box(8.0, 1.05, f, 0.3, 0.2, 0.25)]
    elif f == 0:    # custody vault: the strongroom and its boxes
        o.append(box(1.0, 0.8, f, 3.4, 3.2, 1.5, cls='ax-b--key'))
        for i in range(3):
            for j in range(2):
                o.append(box(5.5 + i * 1.35, 0.9 + j * 1.75, f, 1.0, 1.3, 0.5))
        # the round door on the strongroom's front-right face (the plane x = 4.4)
        cx, cy = P(4.4, 2.4 + YO, f, 0.75)
        k = math.hypot(AX, AY)
        extra = (f'<g class="ax-door" transform="matrix({-AX / k:.4f} {AY / k:.4f} 0 1 {cx:.1f} {cy:.1f})"><circle r="15"/><circle r="9"/>'
                 f'<path d="M-15 0H15M0 -15V15M-10.6 -10.6 10.6 10.6M-10.6 10.6 10.6 -10.6"/></g>')
    o.sort(key=lambda t: t[0])
    return ''.join(s for _, s in o) + extra


def plate(f):
    c = [P(0, 0, f), P(W, 0, f), P(W, D, f), P(0, D, f)]
    th = 7
    l, fr, r = c[3], c[2], c[1]
    edge = f'M{pt(l)} L{pt(fr)} L{pt(r)} v{th} L{fr[0]:.1f},{fr[1] + th:.1f} L{l[0]:.1f},{l[1] + th:.1f} Z'
    gal = f'<path class="ax-gal" d="M{pt(P(0, 6.75, f))} L{pt(P(W, 6.75, f))}"/>'
    return f'<path class="ax-edge" d="{edge}"/>{poly(c, "ax-plate")}{gal}'


FLOORS = [   # index, level tag, name, tagline (right-hand label)
    (6, 'Level 6', 'The board', 'Sets the mandate and the limits'),
    (5, 'Level 5', 'Risk management', 'Checks every order before the market'),
    (4, 'Level 4', 'The fund', 'The portfolio: listed futures only'),
    (3, 'Level 3', 'Intelligence desk', 'Research: markets, policy and news'),
    (2, 'Level 2', 'VECTOR', 'The platform: data, rules and the journal'),
    (1, 'Ground', 'Partners and reporting', 'Subscriptions in, statements out'),
    (0, 'Below ground', 'Custody vault', 'Assets held at the broker'),
]
NODES = {   # the outside world, each level with the floor it deals with: key → (floor, name, what it does, kind)
    'platform': (5, 'Regulated platform', 'supervises the fund', 'party'),
    'admin': (4, 'Administrator', 'values the fund', 'party'),
    'markets': (3, 'Markets', 'prices, policy, news', 'markets'),
    'auditor': (2, 'Auditor', 'examines the accounts', 'party'),
    'partners': (1, 'Partners', 'subscribe, receive reports', 'partners'),
    'broker': (0, 'Broker', 'holds the assets', 'party'),
}
DIRECTORY = [
    ('6', 'Level 6', 'The board', 'Sets the fund’s mandate and its risk limits, and approves any change to either. It reviews performance, risk and conduct every quarter. No individual can alter the rules alone.'),
    ('5', 'Level 5', 'Risk management', 'Every order is checked against the limits before it reaches the market: position size, exit levels, correlation and the daily loss limit. Risk reports to the board, not to the trading desk.'),
    ('4', 'Level 4', 'The fund', 'The portfolio itself: exchange-traded futures on equity indices, rates, currencies, energy and metals. A position is opened only inside the mandate, and only after the risk check.'),
    ('3', 'Level 3', 'Intelligence desk', 'Research. Prices, policy, news and positioning are weighed here, together with what I’ECO’s advisory work sees on the ground in emerging markets. The desk forms views; it does not place trades.'),
    ('2', 'Level 2', 'VECTOR', 'The platform we built. It carries the data, applies the rules to every order and keeps the journal: each decision, its reasoning and its outcome, reconciled daily.'),
    ('1', 'Ground', 'Partners and reporting', 'Where partners come in. Subscriptions are received here, and statements, letters and documents go out through the client portal on a fixed schedule.'),
    ('0', 'Below ground', 'Custody vault', 'Assets will be held in segregated accounts with a tier-one broker, on centrally cleared exchanges. The people who trade can place orders, but cannot move cash.'),
    ('out', 'Outside', 'Independent parties', 'A regulated platform will supervise the fund, an administrator will value it every month, an auditor will examine the accounts every year and the broker will hold the assets. None of them is I’ECO.'),
]

S = lambda f, x=5.0: P(x, GY, f)            # a stop on floor f's gallery
R = lambda f: P(RX, GY, f)                  # the riser at floor f
N = lambda f: (NODE_X + 6, base(f) + D * AY)  # where the outside world meets floor f


def route(points):
    """A polyline and, for chosen points, how far along it they are (0..1)."""
    seg = [math.dist(points[i], points[i + 1]) for i in range(len(points) - 1)]
    total = sum(seg)
    acc, cum = 0.0, [0.0]
    for s in seg:
        acc += s
        cum.append(acc / total)
    return 'M' + ' L'.join(pt(p) for p in points), cum


def mark(n, p, d, title):
    return (f'<g class="ax-m" style="--d: {d:.3f}" transform="translate({p[0]:.1f} {p[1]:.1f})"><title>{T(title)}</title>'
            f'<circle r="12"/><text y="4.2">{n}</text></g>')


def views():
    out = {}
    # capital: partners → ground → vault → the fund → back out to the partners
    back = (NODE_X + 30, base(1) + D * AY)
    pts = [N(1), R(1), S(1), R(1), R(0), S(0), R(0), R(4), S(4), R(4), R(1), back]
    d, cum = route(pts)
    stops = [(1, pts[2], cum[2], 'Capital in', 'Partners subscribe directly into the fund. Nothing passes through I’ECO’s own accounts.'),
             (2, pts[5], cum[5], 'Custody', 'Assets will be held in segregated accounts at a tier-one broker, on centrally cleared exchanges.'),
             (3, pts[8], cum[8], 'The fund', 'Capital is deployed under the fund’s rules: sized by volatility, inside limits set by the board.'),
             (4, pts[11], cum[11], 'Back to you', 'Statements, letters and redemptions flow back to partners through the ground floor, on a fixed schedule.')]
    out['capital'] = (GOLD, [d], stops, 'Capital', 'Follow one subscription through the fund.', '1;0;4', 'partners')
    # information: markets → intelligence → VECTOR → risk → the fund → reporting → partners
    pts = [N(3), R(3), S(3), R(3), R(2), S(2), R(2), R(5), S(5), R(5), R(4), S(4), R(4), R(1), S(1), R(1), N(1)]
    d, cum = route(pts)
    stops = [(1, pts[2], cum[2], 'Research', 'Prices, policy, news and positioning arrive from the markets and are weighed by the intelligence desk.'),
             (2, pts[5], cum[5], 'VECTOR', 'The platform tests the view against the data and records it, with its reasoning, in the journal.'),
             (3, pts[8], cum[8], 'Risk check', 'The proposed position is sized and checked against every limit before any order exists.'),
             (4, pts[11], cum[11], 'Decision', 'Only then is the trade placed, inside the mandate the board has approved.'),
             (5, pts[14], cum[14], 'Your statements', 'Independent reporting is drawn from that record and sent to partners, on schedule.')]
    out['information'] = (GREEN, [d], stops, 'Information', 'How a market fact becomes a decision.', '3;2;5;4;1', 'markets;partners')
    # oversight: the board inside, four independent parties outside, each reaching the floor it checks
    paths, stops = [], [(1, S(6), 0.05, 'The board', 'Approves the mandate, the limits and any change to them, and reviews the fund every quarter.')]
    for i, (key, title, text) in enumerate([('platform', 'Regulated platform', 'The fund will launch on an established, regulated platform that supervises its conduct day to day.'),
                                             ('admin', 'Administrator', 'An independent administrator will value the fund every month and issue the statements.'),
                                             ('auditor', 'Auditor', 'An independent auditor will examine the accounts and the records every year.'),
                                             ('broker', 'Broker', 'A tier-one broker will hold the assets. The people who trade cannot move cash.')]):
        f = NODES[key][0]
        d, _ = route([N(f), R(f), S(f)])
        paths.append(d)
        stops.append((i + 2, S(f), 0.2 + i * 0.16, title, text))
    out['oversight'] = (SILVER, paths, stops, 'Oversight', 'Who approves, and who checks.', '6;5;4;2;0', 'platform;admin;auditor;broker')
    return out


def build():
    V = views()
    order = ['capital', 'oversight', 'information']

    # ---- the drawing
    g = []
    for f in range(NF):
        g.append(f'<g class="ax-fl" data-fl="{f}" style="--f: {f}" tabindex="0" role="button" aria-label="{A(next(n for i, _, n, _ in FLOORS if i == f))}">'
                 f'{plate(f)}{furniture(f)}{poly([P(0, 0, f), P(W, 0, f), P(W, D, f), P(0, D, f)], "ax-hit")}</g>')
    # the roof and its lettering
    zr, th = 2.5, 1.25
    roof = [P(0, 0, 6, zr + th), P(W, 0, 6, zr + th), P(W, D, 6, zr + th), P(0, D, 6, zr + th)]
    lf = [P(0, D, 6, zr + th), P(W, D, 6, zr + th), P(W, D, 6, zr), P(0, D, 6, zr)]
    rf = [P(W, 0, 6, zr + th), P(W, D, 6, zr + th), P(W, D, 6, zr), P(W, 0, 6, zr)]
    tx = P(W / 2, D, 6, zr + 0.36)
    g.append(f'<g class="ax-roof">{poly(lf, "l")}{poly(rf, "r")}{poly(roof, "t")}'
             f'<text transform="translate({tx[0]:.1f} {tx[1]:.1f}) matrix(1 {AY / AX:.4f} 0 1 0 0)">I’ECO CAPITAL</text></g>')
    # corner columns, and the lift core at the left corner
    cols = ''.join(f'<path d="M{pt(P(cx, cy, 0))} L{pt(P(cx, cy, 6, zr))}"/>' for cx, cy in ((0, 0), (W, 0), (W, D), (0, D)))
    core = ''.join(f'<path d="M{pt(P(cx, cy, 0))} L{pt(P(cx, cy, 6, 1.7))}"/>' for cx, cy in ((0.3, 7.7), (1.1, 7.7), (1.1, 6.9)))
    corefill = poly([P(0.3, 7.7, 6, 1.7), P(1.1, 7.7, 6, 1.7), P(1.1, 7.7, 0), P(0.3, 7.7, 0)], 'ax-coref') + poly([P(1.1, 7.7, 6, 1.7), P(1.1, 6.9, 6, 1.7), P(1.1, 6.9, 0), P(1.1, 7.7, 0)], 'ax-coref')
    g.append(f'<g class="ax-cols">{cols}</g><g class="ax-core">{corefill}{core}</g>')

    # ---- labels on the right: the floors
    labs = []
    for f, lv, name, tag in FLOORS:
        rc = P(W, 0, f)
        y = rc[1]
        labs.append(f'<g class="ax-lab" data-fl="{f}"><path d="M{rc[0] + 6:.1f} {y:.1f}H{rc[0] + 30:.1f}"/><text class="ax-lv" x="{rc[0] + 40:.1f}" y="{y - 17:.1f}">{T(lv)}</text>'
                    f'<text class="ax-nm" x="{rc[0] + 40:.1f}" y="{y + 5:.1f}">{T(name)}</text><text class="ax-tg" x="{rc[0] + 40:.1f}" y="{y + 25:.1f}">{T(tag)}</text></g>')
    # ---- the outside world on the left
    nodes = []
    for key, (f, name, what, kind) in NODES.items():
        y = base(f) + D * AY
        lc = P(0, D, f)
        nodes.append(f'<g class="ax-node ax-node--{kind}" data-node="{key}"><text class="ax-nn" x="{NODE_X - 6:.1f}" y="{y - 1:.1f}" text-anchor="end">{T(name)}</text>'
                     f'<text class="ax-nw" x="{NODE_X - 6:.1f}" y="{y + 16:.1f}" text-anchor="end">{T(what)}</text><path d="M{NODE_X + 6:.1f} {y:.1f}H{lc[0] - 4:.1f}"/></g>')
    nodes.append(f'<text class="ax-side" x="{NODE_X - 6:.1f}" y="{base(6) + D * AY - 1:.1f}" text-anchor="end">{T("Outside the building")}</text>')

    # ---- the three lines
    layers = []
    for v in order:
        col, paths, stops, *_ = V[v]
        pp = ''.join(f'<path class="ax-path-bg" d="{d}"/><path class="ax-path" d="{d}" pathLength="1" style="--k: {i}"/>' for i, d in enumerate(paths))
        mm = ''.join(mark(n, p, d, t) for n, p, d, t, _ in stops)
        layers.append(f'<g class="ax-view" data-axv="{v}" style="--vc: {col}">{pp}{mm}</g>')

    svg = (f'<svg class="ax-svg" viewBox="0 0 {VW} {VH}" role="img" aria-label="{A("I’ECO Capital drawn as a see-through building of seven levels, from the custody vault to the board room")}">'
           f'{"".join(g)}<g class="ax-labs">{"".join(labs)}</g><g class="ax-nodes">{"".join(nodes)}</g>{"".join(layers)}</svg>')

    # ---- tabs, directory, legends
    tabs = (f'<button type="button" data-axv="building" aria-pressed="true" style="--vc: #FFFFFF"><i></i>{T("The building")}<span>{T("Seven levels, each with one job.")}</span></button>'
            + ''.join(f'<button type="button" data-axv="{v}" aria-pressed="false" style="--vc: {V[v][0]}"><i></i>{T(V[v][3])}<span>{T(V[v][4])}</span></button>' for v in order))
    direc = ''.join(f'<li data-fl="{k}" tabindex="0"><span class="ax-dl">{T(lv)}</span><b>{T(name)}</b><p>{T(text)}</p></li>' for k, lv, name, text in DIRECTORY)
    legends = ''.join(
        f'<ol class="ax-legend" data-axv="{v}" style="--vc: {V[v][0]}">'
        + ''.join(f'<li style="--d: {d:.3f}"><span class="ax-n">{n}</span><div><b>{T(t)}</b><p>{T(x)}</p></div></li>' for n, _, d, t, x in V[v][2]) + '</ol>'
        for v in order)
    lit = ' '.join(f'data-lit-{v}="{V[v][5]}" data-nodes-{v}="{V[v][6]}"' for v in order)

    return f"""<section id="structure" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('The structure', True)}{h2('How I’ECO Capital is built', True)}
<p class="vx-p vx-p--dark">{T('Seven levels, each with one job, and nothing hidden between them. Read the building floor by floor, or follow one of three lines through it: where the capital goes, who approves and checks, and how a market fact becomes a decision.')}</p></div>
<figure class="ax" data-ax data-view="building" {lit}>
<div class="ax-tabs" role="group" aria-label="{A('How I’ECO Capital is built')}">{tabs}</div>
<div class="ax-draw">{svg}</div>
<div class="ax-below">
<ol class="ax-dir" data-axv="building">{direc}</ol>
{legends}
</div>
<figcaption class="ax-cap">{T('Structure as planned for launch. The regulated platform, administrator, auditor and broker will be independent of I’ECO.')}</figcaption>
</figure>
</div>
</section>"""
