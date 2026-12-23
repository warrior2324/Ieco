"""The I'ECO Capital building, version two (12 Dec 2026).

One engraved cross-section, three ways to read it. Tabs switch between three passes:
  capital     (gold)   how a founding partner's money moves: in, custody, the floor, back out
  oversight   (silver) who checks the fund, and that none of them is I'ECO
  information (green)  how data becomes a decision and a statement, through VECTOR
Each pass is one line with three or four stops, so each is simpler than the old six-stop tour,
but the three together say more. All copy is in the future tense: the structure is planned, not running."""
from vx_common import T, A, eb, h2

GOLD, SILVER, GREEN = '#D8B66A', '#AFC0C9', '#20CE88'
W = 'rgba(255,255,255,.42)'   # drawn lines
F = 'rgba(255,255,255,.16)'   # fine detail

VIEWS = [
    ('capital', 'Capital', GOLD,
     'M18 470H264V581H560V420H680V204H372H18',
     [(1, 160, 470, 'Capital in', 'Founding partners subscribe directly into the fund.'),
      (2, 420, 581, 'Custody', 'Assets will be held in segregated accounts at a tier-one broker, on centrally cleared exchanges.'),
      (3, 610, 420, 'The trading floor', 'Capital is deployed under the fund’s rules: sized by volatility, inside fixed limits.'),
      (4, 372, 204, 'Back to you', 'Returns and reporting flow back to partners; nothing stays hidden inside the building.')],
     'Follow one subscription through the fund.'),
    ('oversight', 'Oversight', SILVER,
     'M650 229H1040',
     [(1, 690, 229, 'Regulated platform', 'The fund will launch on an established, regulated platform that supervises it day to day.'),
      (2, 790, 229, 'Administrator', 'An independent administrator will value the fund every month and issue the statements.'),
      (3, 890, 229, 'Auditor', 'An independent auditor will examine the accounts every year.'),
      (4, 980, 229, 'Broker', 'A tier-one broker holds the assets; the people who trade cannot move cash.')],
     'Four independent parties. None of them is I\'ECO.'),
    ('information', 'Information', GREEN,
     'M1182 380H916H610V204H372H18',
     [(1, 1130, 380, 'Markets in', 'Prices, news, policy and positioning arrive from the markets we follow every day.'),
      (2, 845, 380, 'VECTOR', 'Our in-house platform turns that intelligence into disciplined decisions, inside the limits.'),
      (3, 610, 300, 'The journal', 'Every decision is recorded with its reasoning and reconciled daily, from day one.'),
      (4, 372, 204, 'Your statements', 'Independent reporting is drawn from that record, on a schedule.')],
     'How a market fact becomes a decision, and a statement.')]

ROOMS = {
    'hall': (158, 330, 214, 182, 'Entrance hall'),
    'vault': (158, 538, 884, 86, 'Custody vault'),
    'floor': (380, 330, 402, 182, 'Trading floor'),
    'tech': (790, 330, 252, 182, 'VECTOR'),
    'check': (612, 166, 430, 126, 'Independent oversight'),
    'report': (158, 166, 446, 126, 'Reporting'),
}
# which rooms wake up at each stop of each view
LIT = {'capital': ['hall', 'vault', 'floor', 'report'],
       'oversight': ['check', 'check', 'check', 'check'],
       'information': ['tech', 'tech', 'floor', 'report']}


def _shell():
    rooms = ''.join(f'<rect class="bl-room" data-room="{k}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
                    f'<text class="bl-rl" data-room="{k}" x="{x + 12}" y="{y + 20}">{T(l).upper()}</text>'
                    for k, (x, y, w, h, l) in ROOMS.items())
    cols = ''
    for cx in (38, 84, 130):
        cols += f'<rect x="{cx - 11}" y="336" width="22" height="176" fill="none" stroke="{W}"/>' + \
                ''.join(f'<path d="M{cx + d} 340V508" stroke="{F}"/>' for d in (-5, 0, 5)) + \
                f'<rect x="{cx - 15}" y="328" width="30" height="8" fill="none" stroke="{W}"/><rect x="{cx - 15}" y="512" width="30" height="8" fill="none" stroke="{W}"/>'
    steps = ''.join(f'<path d="M{6 + i * 10} {520 + i * 8}H150" stroke="{W}"/>' for i in range(3))
    vault_door = (f'<circle cx="300" cy="581" r="30" fill="none" stroke="{W}"/><circle cx="300" cy="581" r="22" fill="none" stroke="{F}"/>'
                  + ''.join(f'<path d="M300 581L{300 + 22 * c:.1f} {581 + 22 * s:.1f}" stroke="{F}"/>'
                            for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)))
                  + ''.join(f'<rect x="{x}" y="560" width="52" height="44" fill="none" stroke="{F}"/>' for x in (420, 490, 560, 630, 700, 770, 840, 910)))
    mon = lambda x, y: f'<rect x="{x}" y="{y}" width="42" height="26" rx="2" fill="none" stroke="{F}"/><path d="M{x + 21} {y + 26}v6M{x + 13} {y + 32}h16" stroke="{F}"/>'
    floor_ic = mon(430, 430) + mon(484, 430) + mon(538, 430) + mon(600, 430) + mon(654, 430)
    vglyph = f'<path d="M886 376 912 436 938 376" fill="none" stroke="{GREEN}" stroke-opacity=".8" stroke-width="2.2" stroke-linejoin="round"/><rect x="848" y="462" width="136" height="34" rx="3" fill="none" stroke="{F}"/><path d="M862 470v18M876 470v18M890 470v18" stroke="{F}"/><circle cx="968" cy="479" r="3" fill="{GREEN}" fill-opacity=".6"/>'
    pill = lambda x: f'<path d="M{x - 9} 244h18M{x - 7} 248v30M{x} 248v30M{x + 7} 248v30M{x - 10} 280h20" stroke="{F}" fill="none"/>'
    checks = ''.join(pill(x) + f'<text class="bl-sm" x="{x}" y="296">{T(t)}</text>'
                     for x, t in ((690, 'Platform'), (790, 'Administrator'), (890, 'Auditor'), (980, 'Broker')))
    docs = ''.join(f'<rect x="{x}" y="{216 + o}" width="40" height="52" fill="none" stroke="{F}"/><path d="M{x + 8} {230 + o}h24M{x + 8} {238 + o}h24M{x + 8} {246 + o}h16" stroke="{F}"/>'
                   for x, o in ((420, 18), (468, 12), (516, 18)))
    return f"""<defs><pattern id="bl-hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V8" stroke="rgba(255,255,255,.14)" stroke-width="1"/></pattern></defs>
<path d="M0 520H1200" stroke="{W}"/><rect x="0" y="520" width="1200" height="140" fill="url(#bl-hatch)" opacity=".5"/>
<rect x="150" y="530" width="900" height="102" fill="#001501" stroke="{W}"/>
<path d="M120 150 600 36 1080 150Z" fill="#001501" stroke="{W}"/><path d="M168 142 600 52 1032 142" fill="none" stroke="{F}"/>
<text class="bl-frieze" x="600" y="128">I\'ECO CAPITAL</text>
<rect x="110" y="150" width="980" height="14" fill="#001501" stroke="{W}"/>
<rect x="150" y="164" width="900" height="356" fill="#001501" stroke="{W}"/>
<rect x="150" y="294" width="900" height="34" fill="url(#bl-hatch)" stroke="{W}"/>
<path d="M606 164V294M376 328V520M786 328V520" stroke="{W}"/>
<rect x="150" y="420" width="8" height="92" fill="#001501"/><path d="M150 420V512" stroke="{GOLD}" stroke-opacity=".45" stroke-dasharray="3 4"/>
<rect x="150" y="182" width="8" height="80" fill="#001501"/><path d="M150 182V262" stroke="{GOLD}" stroke-opacity=".45" stroke-dasharray="3 4"/>
<path d="M18 294H150M18 330H150" stroke="{W}"/><rect x="18" y="294" width="132" height="36" fill="none" stroke="{W}"/>
{cols}{steps}
{rooms}{vault_door}{floor_ic}{vglyph}{checks}{docs}"""


def build():
    tabs = ''.join(f'<button type="button" data-bview="{k}" aria-pressed="{"true" if i == 0 else "false"}" style="--vc: {c}"><i></i>{T(lab)}<span>{T(sub)}</span></button>'
                   for i, (k, lab, c, _, _s, sub) in enumerate(VIEWS))
    layers, legends = '', ''
    for k, lab, c, path, stops, _sub in VIEWS:
        marks = ''.join(f'<g class="bl-m" data-n="{n}" style="--d: {0.12 + (n - 1) * 0.26}"><circle cx="{x}" cy="{y}" r="13"/><text x="{x}" y="{y + 4.5}">{n}</text></g>' for n, x, y, _t, _l in stops)
        drops = ''
        if k == 'oversight':
            drops = ''.join(f'<path class="bl-drop" d="M{x} 242V{"538" if x == 980 else "330"}" style="--d: {0.12 + (i) * 0.26}"/>' for i, x in enumerate((690, 790, 890, 980)))
        layers += (f'<g class="bl-view" data-bview="{k}" style="--vc: {c}">'
                   f'<path class="bl-path-bg" d="{path}"/><path class="bl-path" d="{path}" pathLength="1"/>{drops}{marks}</g>')
        legends += ('<ol class="bl-legend" data-bview="' + k + '">'
                    + ''.join(f'<li style="--d: {0.12 + (n - 1) * 0.26}"><span class="bl-n" style="--vc: {c}">{n}</span><div><b>{T(t)}</b><p>{T(l)}</p></div></li>' for n, x, y, t, l in stops)
                    + '</ol>')
    arrows = (f'<g class="bl-g bl-g-in"><rect x="12" y="443" width="100" height="17" fill="#001501"/><text class="bl-out" x="18" y="456">{T("Partners")}</text></g>'
              f'<g class="bl-g bl-g-out"><text class="bl-out" x="18" y="190">{T("Partners")}</text><path class="bl-arrow" d="M30 198l-10 6 10 6"/></g>')
    lit = ' '.join(f"data-lit-{k}='{';'.join(LIT[k])}'" for k in LIT)
    return f"""<section id="structure" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head vx-reveal">{eb('The structure', True)}{h2('How the fund will work', True)}
<p class="vx-p vx-p--dark">{T('One building, read three ways. Choose a line to follow: where the capital goes, who checks it, and how information becomes a decision. Every part of this structure is planned for launch and will be in place before outside capital is.')}</p></div>
<figure class="bl" data-bl data-view="capital" {lit}>
<div class="bl-tabs" role="tablist" aria-label="{A('How the fund will work')}">{tabs}</div>
<div class="bl-draw"><svg class="bl-svg" viewBox="0 0 1200 660" role="img" aria-label="{A('I\'ECO Capital drawn as a cross-section, read as three paths: capital, oversight and information')}">{_shell()}{arrows}{layers}</svg></div>
<div class="bl-legends">{legends}</div>
<figcaption class="bl-cap">{T('Structure as planned for launch. The administrator, auditor, platform and broker will be independent of I\'ECO.')}</figcaption>
</figure>
</div>
</section>"""
