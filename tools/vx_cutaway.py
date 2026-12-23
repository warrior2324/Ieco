"""I'ECO Capital as an architect's cross-section (12 Dec 2026).
A still drawing of the building, cut open, with one gold line tracing the money through it in a single slow
pass: in at the door, down to custody, up through VECTOR, out to the two desks, past the independent checks,
and back to the investor through reporting. Six numbered stops, one line each."""
from vx_common import T, A, eb, h2

GOLD = '#D8B66A'


def build():
    W = 'rgba(255,255,255,.42)'      # drawn lines
    F = 'rgba(255,255,255,.16)'      # fine detail
    rooms = {  # id: (x, y, w, h, label)
        'hall': (158, 330, 214, 182, 'Entrance hall'),
        'vault': (158, 538, 884, 86, 'Custody vault'),
        'engine': (380, 330, 402, 182, 'VECTOR'),
        'fut': (790, 330, 252, 87, 'Futures desk'),
        'dig': (790, 425, 252, 87, 'Digital desk'),
        'check': (612, 166, 430, 126, 'Independent checks'),
        'report': (158, 166, 446, 126, 'Reporting'),
    }
    room_svg = ''.join(f'<rect class="cw-room" data-room="{k}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
                       f'<text class="cw-rl" x="{x + 12}" y="{y + 20}">{T(l).upper()}</text>' for k, (x, y, w, h, l) in rooms.items())
    # portico columns, fluted
    cols = ''
    for cx in (38, 84, 130):
        cols += f'<rect x="{cx - 11}" y="336" width="22" height="176" fill="none" stroke="{W}"/>' + ''.join(f'<path d="M{cx + d} 340V508" stroke="{F}"/>' for d in (-5, 0, 5))
        cols += f'<rect x="{cx - 15}" y="328" width="30" height="8" fill="none" stroke="{W}"/><rect x="{cx - 15}" y="512" width="30" height="8" fill="none" stroke="{W}"/>'
    steps = ''.join(f'<path d="M{6 + i * 10} {520 + i * 8}H150" stroke="{W}"/>' for i in range(3))
    # icons inside the rooms
    vault_door = (f'<g class="cw-ic" data-room="vault"><circle cx="300" cy="581" r="30" fill="none" stroke="{W}"/><circle cx="300" cy="581" r="22" fill="none" stroke="{F}"/>'
                  + ''.join(f'<path d="M300 581L{300 + 22 * c:.1f} {581 + 22 * s:.1f}" stroke="{F}"/>' for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)))
                  + ''.join(f'<rect x="{x}" y="560" width="52" height="44" fill="none" stroke="{F}"/>' for x in (420, 490, 560, 630, 700, 770, 840, 910)) + '</g>')
    engine = (f'<g class="cw-ic" data-room="engine"><path d="M424 378 453 438 482 378" fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-linejoin="round"/>'
              f'<rect x="430" y="462" width="110" height="34" rx="3" fill="none" stroke="{F}"/><rect x="560" y="462" width="110" height="34" rx="3" fill="none" stroke="{F}"/><rect x="690" y="462" width="70" height="34" rx="3" fill="none" stroke="{F}"/></g>')
    mon = lambda x, y: f'<rect x="{x}" y="{y}" width="42" height="26" rx="2" fill="none" stroke="{F}"/><path d="M{x + 21} {y + 26}v6M{x + 13} {y + 32}h16" stroke="{F}"/>'
    desks = f'<g class="cw-ic" data-room="fut">{mon(870, 368)}{mon(924, 368)}{mon(978, 368)}</g><g class="cw-ic" data-room="dig">{mon(870, 462)}{mon(924, 462)}{mon(978, 462)}</g>'
    pill = lambda x: f'<path d="M{x - 9} 224h18M{x - 7} 228v36M{x} 228v36M{x + 7} 228v36M{x - 10} 266h20" stroke="{F}" fill="none"/>'
    checks = ('<g class="cw-ic" data-room="check">' + ''.join(pill(x) + f'<text class="cw-sm" x="{x}" y="282">{T(t)}</text>' for x, t in
              ((690, 'Platform'), (790, 'Administrator'), (890, 'Auditor'), (980, 'Broker'))) + '</g>')
    docs = ('<g class="cw-ic" data-room="report">' + ''.join(f'<rect x="{x}" y="{204 + o}" width="40" height="52" fill="none" stroke="{F}"/><path d="M{x + 8} {218 + o}h24M{x + 8} {226 + o}h24M{x + 8} {234 + o}h16" stroke="{F}"/>'
                                                          for x, o in ((420, 18), (468, 12), (516, 18))) + '</g>')
    # the money path and its six stops
    path = 'M18 470H158 L264 470 V581 H560 V410 H916 V204 H372 H150 H18'
    stops = [  # n, x, y, delay share (0..1 of the pass), title, line
        (1, 160, 470, .04, 'Capital in', 'Investors subscribe to I\'ECO Capital through the front door.'),
        (2, 420, 581, .2, 'Custody', 'Held in segregated accounts at a tier-one broker and valued monthly by an independent administrator.'),
        (3, 640, 410, .42, 'VECTOR', 'Intelligence, risk control and a record of every decision, in one secure environment.'),
        (4, 916, 410, .56, 'Two desks', 'Global macro futures at the core; digital assets and event markets alongside.'),
        (5, 740, 204, .74, 'Independent checks', 'A regulated platform, administrator, auditor and broker, none of them I\'ECO.'),
        (6, 372, 204, .9, 'Reporting', 'Statements, letters and audited accounts, delivered through the client portal.'),
    ]
    marks = ''.join(f'<g class="cw-m" data-n="{n}" style="--d: {d}" tabindex="0" role="button" aria-label="{A(str(n) + ". " + T(t))}"><circle cx="{x}" cy="{y}" r="13"/><text x="{x}" y="{y + 4.5}">{n}</text></g>'
                    for n, x, y, d, t, _ in stops)
    room_of = {1: 'hall', 2: 'vault', 3: 'engine', 4: 'fut dig', 5: 'check', 6: 'report'}
    legend = ''.join(f'<li data-n="{n}" data-rooms="{room_of[n]}" style="--d: {d}"><span class="cw-n">{n}</span><div><b>{T(t)}</b><p>{T(l)}</p></div></li>' for n, x, y, d, t, l in stops)

    svg = f"""<svg class="cw-svg" viewBox="0 0 1200 660" role="img" aria-label="{A(T('I\'ECO Capital drawn as a cross-section, with the path of investor capital through it'))}">
<defs><pattern id="cw-hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V8" stroke="rgba(255,255,255,.14)" stroke-width="1"/></pattern></defs>
<path d="M0 520H1200" stroke="{W}"/><rect x="0" y="520" width="1200" height="140" fill="url(#cw-hatch)" opacity=".5"/>
<rect x="150" y="530" width="900" height="102" fill="#001501" stroke="{W}"/>
<path d="M120 150 600 36 1080 150Z" fill="#001501" stroke="{W}"/><path d="M168 142 600 52 1032 142" fill="none" stroke="{F}"/>
<text class="cw-frieze" x="600" y="128">I\'ECO CAPITAL</text>
<rect x="110" y="150" width="980" height="14" fill="#001501" stroke="{W}"/>
<rect x="150" y="164" width="900" height="356" fill="#001501" stroke="{W}"/>
<rect x="150" y="294" width="900" height="34" fill="url(#cw-hatch)" stroke="{W}"/>
<path d="M606 164V294M376 328V520M786 328V520M786 421H1050" stroke="{W}"/>
<rect x="150" y="420" width="8" height="92" fill="#001501"/><path d="M150 420V512" stroke="{GOLD}" stroke-opacity=".45" stroke-dasharray="3 4"/>
<rect x="150" y="182" width="8" height="80" fill="#001501"/><path d="M150 182V262" stroke="{GOLD}" stroke-opacity=".45" stroke-dasharray="3 4"/>
<path d="M18 294H150M18 330H150" stroke="{W}"/><rect x="18" y="294" width="132" height="36" fill="none" stroke="{W}"/>
{cols}{steps}
<path d="M250 512 V532 M278 512V532" stroke="{F}"/>
{room_svg}{vault_door}{engine}{desks}{checks}{docs}
<path class="cw-path-bg" d="{path}"/>
<path class="cw-path" d="{path}" pathLength="1"/>
<rect x="12" y="443" width="92" height="17" fill="#001501"/><text class="cw-out" x="18" y="456">{T('Investors')}</text><text class="cw-out" x="18" y="190">{T('Investors')}</text>
<path class="cw-arrow" d="M30 198l-10 6 10 6"/>
{marks}
</svg>"""
    return f"""<section id="capital" class="vx-sec vx-sec--cw" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('I\'ECO Capital', True)}{h2('The fund that trades on VECTOR', True)}
<p class="vx-p vx-p--dark">{T('I\'ECO’s own investment fund, built the way institutional investors expect: independent valuation, an independent audit, segregated custody and regular reporting. Follow the gold line to see how one investment moves through it.')}</p></div>
<figure class="cw" data-cw>
<div class="cw-draw">{svg}</div>
<ol class="cw-legend">{legend}</ol>
</figure>
</div>
</section>"""
