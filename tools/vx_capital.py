"""I'ECO Capital as a bank: a classical facade you can enter, a hall of rooms you can open, and a
sequence that shows how every part connects."""
import json, html
from vx_common import T, A, eb, h2

INK = '#DCF5EA'      # line work on the dark ground
MUTE = 'rgba(220,245,234,.34)'
GOLD = '#D8B66A'


def col(cx, top, bot, w=34):
    """A fluted column with base and capital."""
    s = [f'<rect x="{cx - w / 2}" y="{top + 18}" width="{w}" height="{bot - top - 34}" fill="url(#bk-shaft)" stroke="{INK}" stroke-opacity=".55"/>']
    for k in (-9, -3, 3, 9):
        s.append(f'<path d="M{cx + k} {top + 24}V{bot - 22}" stroke="{INK}" stroke-opacity=".22"/>')
    s.append(f'<path d="M{cx - w / 2 - 8} {top + 18}h{w + 16}l-4 -8h{-(w + 8)}z" fill="#0A2A17" stroke="{INK}" stroke-opacity=".6"/>')
    s.append(f'<path d="M{cx - w / 2 - 4} {top + 10}q-6 -6 0 -10h{w + 8}q6 4 0 10z" fill="#0A2A17" stroke="{INK}" stroke-opacity=".6"/>')
    s.append(f'<rect x="{cx - w / 2 - 6}" y="{bot - 16}" width="{w + 12}" height="8" fill="#0A2A17" stroke="{INK}" stroke-opacity=".6"/>')
    s.append(f'<rect x="{cx - w / 2 - 10}" y="{bot - 8}" width="{w + 20}" height="8" fill="#0A2A17" stroke="{INK}" stroke-opacity=".6"/>')
    return ''.join(s)


def arch(x0, x1, base, top, cls='', glow=False):
    r = (x1 - x0) / 2
    d = f'M{x0} {base}V{top + r}A{r} {r} 0 0 1 {x1} {top + r}V{base}'
    fill = 'url(#bk-door)' if glow else '#04140A'
    return f'<path class="{cls}" d="{d}Z" fill="{fill}" stroke="{INK}" stroke-opacity=".5"/><path d="M{x0 - 8} {base}V{top + r}A{r + 8} {r + 8} 0 0 1 {x1 + 8} {top + r}V{base}" fill="none" stroke="{INK}" stroke-opacity=".25"/>'


def exterior():
    W, H = 1200, 720
    g = [f'<svg class="bk-ext" viewBox="0 0 {W} {H}" role="img" aria-label="{A("I\'ECO Capital drawn as a classical bank")}">',
         '<defs><linearGradient id="bk-shaft" x1="0" x2="1"><stop offset="0" stop-color="#0E3A22"/><stop offset=".5" stop-color="#16502F"/><stop offset="1" stop-color="#0C321D"/></linearGradient>'
         f'<radialGradient id="bk-door" cx=".5" cy=".75" r=".8"><stop offset="0" stop-color="{GOLD}" stop-opacity=".95"/><stop offset=".55" stop-color="#8A6B2C" stop-opacity=".55"/><stop offset="1" stop-color="#04140A"/></radialGradient>'
         '<radialGradient id="bk-sky" cx=".5" cy=".55" r=".7"><stop offset="0" stop-color="#0F4A2A" stop-opacity=".9"/><stop offset="1" stop-color="#001501" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="bk-dome" x1="0" x2="1"><stop offset="0" stop-color="#0B2D19"/><stop offset=".5" stop-color="#145233"/><stop offset="1" stop-color="#0B2D19"/></linearGradient></defs>',
         f'<ellipse cx="600" cy="420" rx="620" ry="330" fill="url(#bk-sky)"/>']
    # dome and drum
    g.append(f'<g class="bk-dome" data-hs="dome"><path d="M470 214A130 130 0 0 1 730 214Z" fill="url(#bk-dome)" stroke="{INK}" stroke-opacity=".6"/>')
    for k in range(-3, 4):
        g.append(f'<path d="M{600 + k * 34} 214Q{600 + k * 22} 120 600 86" fill="none" stroke="{INK}" stroke-opacity=".2"/>')
    g.append(f'<rect x="586" y="58" width="28" height="30" fill="#0A2A17" stroke="{INK}" stroke-opacity=".6"/><path d="M582 58h36l-18 -20z" fill="#0A2A17" stroke="{INK}" stroke-opacity=".6"/><circle cx="600" cy="32" r="4" fill="{GOLD}"/>')
    g.append(f'<rect x="456" y="214" width="288" height="34" fill="#0A2A17" stroke="{INK}" stroke-opacity=".55"/>')
    for k in range(9):
        g.append(f'<rect x="{470 + k * 30}" y="222" width="12" height="20" rx="6" fill="#04140A" stroke="{INK}" stroke-opacity=".3"/>')
    g.append('</g>')
    # pediment, frieze and cornice
    g.append(f'<g class="bk-ped" data-hs="ped"><path d="M130 330L600 236L1070 330Z" fill="#0B2D19" stroke="{INK}" stroke-opacity=".7"/><path d="M178 322L600 250L1022 322Z" fill="#082414" stroke="{INK}" stroke-opacity=".3"/>')
    for r, o in ((30, .55), (21, .4), (12, .7)):
        g.append(f'<circle cx="600" cy="292" r="{r}" fill="none" stroke="{GOLD}" stroke-opacity="{o}"/>')
    g.append(f'<path d="M591 284 600 301 609 284" fill="none" stroke="{GOLD}" stroke-width="2.4"/></g>')
    g.append(f'<rect x="118" y="330" width="964" height="14" fill="#0E3A22" stroke="{INK}" stroke-opacity=".6"/>')
    g.append(f'<rect x="138" y="344" width="924" height="40" fill="#0A2A17" stroke="{INK}" stroke-opacity=".5"/>')
    g.append(f'<text class="bk-frieze" x="600" y="372" text-anchor="middle">I\'ECO CAPITAL</text>')
    for x in range(160, 1060, 60):
        if abs(x - 600) > 150:
            g.append(f'<path d="M{x} 352v24M{x + 6} 352v24" stroke="{INK}" stroke-opacity=".22"/>')
    g.append(f'<rect x="150" y="384" width="900" height="12" fill="#0E3A22" stroke="{INK}" stroke-opacity=".6"/>')
    # wall, arches, doors
    g.append(f'<rect x="166" y="396" width="868" height="226" fill="#061A0E" stroke="{INK}" stroke-opacity=".25"/>')
    g.append(arch(268, 400, 622, 470))
    g.append(arch(800, 932, 622, 470))
    g.append(f'<g class="bk-door" data-hs="door" tabindex="0" role="button" aria-label="{A("Enter I\'ECO Capital")}">' + arch(522, 678, 622, 432, 'bk-door-a', glow=True))
    g.append(f'<path d="M600 520v102" stroke="#3B2C10" stroke-opacity=".6"/><circle cx="590" cy="572" r="3" fill="#3B2C10"/><circle cx="610" cy="572" r="3" fill="#3B2C10"/></g>')
    for x0 in (268, 800):
        for k in range(1, 4):
            g.append(f'<path d="M{x0 + 22} {470 + 66 + k * 24}h88" stroke="{INK}" stroke-opacity=".12"/>')
    # colonnade
    g.append('<g class="bk-cols" data-hs="cols">')
    for cx in (200, 318, 470, 545, 655, 730, 882, 1000):
        g.append(col(cx, 396, 622))
    g.append('</g>')
    # steps
    g.append(f'<g class="bk-steps" data-hs="steps"><rect x="150" y="622" width="900" height="14" fill="#0E3A22" stroke="{INK}" stroke-opacity=".55"/>')
    for k, (x0, x1) in enumerate(((128, 1072), (106, 1094), (84, 1116))):
        g.append(f'<rect x="{x0}" y="{636 + k * 14}" width="{x1 - x0}" height="14" fill="{["#0C321D", "#0A2A17", "#082414"][k]}" stroke="{INK}" stroke-opacity=".45"/>')
    g.append('</g>')
    g.append(f'<path d="M40 678H1160" stroke="{INK}" stroke-opacity=".2"/>')
    # lamps
    for x in (96, 1104):
        g.append(f'<path d="M{x} 678V560" stroke="{INK}" stroke-opacity=".5"/><circle cx="{x}" cy="552" r="9" fill="{GOLD}" fill-opacity=".85"/><circle cx="{x}" cy="552" r="24" fill="{GOLD}" fill-opacity=".12"/>')
    g.append('</svg>')
    return ''.join(g)


ROOMS = [  # key, title, short, body, facts, icon (svg inner, 64 box)
    ('vault', 'Investors’ capital', 'The vault',
     'Investor capital sits in segregated custody with a tier-one, regulated broker, on centrally cleared exchanges. It is valued every month by an independent administrator and audited every year.',
     [('Custody', 'Tier-one, regulated broker'), ('Valuation', 'Independent administrator, monthly'), ('Audit', 'Independent, annual')],
     '<circle cx="32" cy="32" r="20"/><circle cx="32" cy="32" r="11"/><path d="M32 12v9M32 43v9M12 32h9M43 32h9"/>'),
    ('fund', 'I\'ECO Capital', 'The fund',
     'I\'ECO’s own investment fund, managed on VECTOR. Global macro futures sit at the core, traded through the deepest, centrally cleared markets, with a systematic research track alongside the discretionary desk.',
     [('Strategy', 'Global macro futures at the core'), ('Track record', 'Built first on I\'ECO’s own capital'), ('Seed partners', 'Founding terms, set out in the offering documents')],
     '<path d="M10 52h44M14 52V28M26 52V28M38 52V28M50 52V28M8 28 32 12 56 28Z"/>'),
    ('engine', 'VECTOR', 'The engine room',
     'The platform the fund trades on. Intelligence, risk control and a complete record of every decision in one environment, encrypted end to end and designed around the NIST post-quantum standards.',
     [('Intelligence', 'Ranked wire, overnight brief, Ask VECTOR'), ('Control', 'Volatility sizing, limits, circuit breakers'), ('Record', 'Journal and daily reconciliation')],
     '<path d="M14 14 32 50 50 14"/><circle cx="32" cy="32" r="26" stroke-dasharray="3 6"/>'),
    ('desks', 'Trading desks', 'Two desks',
     'The global macro futures desk is the core. The digital assets and event markets desk is research-led, with its own capital, limits and track record, and only scales once proven.',
     [('Futures desk', 'Equity indices, rates, currencies, energy, metals'), ('Digital desk', 'Crypto perpetual futures, event markets'), ('Shared', 'One intelligence layer, the same rules')],
     '<rect x="8" y="16" width="22" height="16" rx="2"/><rect x="34" y="16" width="22" height="16" rx="2"/><path d="M19 32v8M45 32v8M8 44h48"/>'),
    ('portal', 'Client portal', 'The gallery',
     'Where investors see everything: net asset value, allocation, statements, letters and audited accounts, prepared independently and on a regular schedule.',
     [('Monthly', 'NAV statement from the administrator'), ('Quarterly', 'Investor letter and risk review'), ('Annually', 'Audited financial statements')],
     '<rect x="10" y="14" width="44" height="30" rx="3"/><path d="M24 52h16M32 44v8M16 34l8-7 6 5 12-11"/>'),
]
NICHES = [
    ('oversight', 'Independent oversight', 'The pillars',
     'Four independent parties hold the structure up. None of them is I\'ECO, and each checks a different part of the fund.',
     [('Regulated platform', 'Acts as the fund’s manager'), ('Administrator', 'Calculates the net asset value'), ('Auditor', 'Signs off the accounts'), ('Broker', 'Holds the assets in custody')],
     ''),
    ('seed', 'Capital raised', 'The seed round',
     'The seed round is open to a small group of professional investors who want to back the strategy from day one, on founding terms.',
     [('Status', 'Open to founding partners'), ('Terms', 'Set out in the offering documents'), ('Next step', 'Register interest or book a call')],
     ''),
]
EXT = [
    ('dome', 'Room to grow', 'Over time, a standalone fund for institutional allocators, with more markets and strategies added as each is proven.'),
    ('ped', 'I\'ECO Capital', 'The fund that trades on VECTOR: the platform’s intelligence, its risk discipline and its independent record, in one investable strategy.'),
    ('cols', 'Independent oversight', 'A regulated platform, an administrator, an auditor and a tier-one broker. The pillars that hold the fund up are independent of I\'ECO.'),
    ('steps', 'Investors’ capital', 'The foundation of the house: held in segregated custody and valued independently every month.'),
    ('door', 'Enter', 'Step inside to see how the fund is put together.'),
]
LINKS = [
    ('vault', 'fund', 'Investors’ capital funds I\'ECO Capital, held in segregated custody.'),
    ('fund', 'engine', 'The fund runs on VECTOR: intelligence, control and record in one place.'),
    ('engine', 'desks', 'VECTOR feeds both desks with the same evidence, under the same rules.'),
    ('desks', 'oversight', 'Every trade is reconciled, valued and audited by independent parties.'),
    ('oversight', 'portal', 'Independent figures reach investors through the client portal.'),
    ('portal', 'vault', 'Investors see everything, and the circle closes. The puzzle is complete.'),
]


def interior():
    W, H = 1200, 720
    vx, vy = 600, 330
    g = [f'<svg class="bk-int" viewBox="0 0 {W} {H}" role="img" aria-label="{A("Inside I\'ECO Capital")}">',
         f'<defs><radialGradient id="bk-hall" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#14532F"/><stop offset=".6" stop-color="#062414"/><stop offset="1" stop-color="#010E05"/></radialGradient>'
         f'<radialGradient id="bk-room" cx=".5" cy=".7" r=".8"><stop offset="0" stop-color="{GOLD}" stop-opacity=".32"/><stop offset="1" stop-color="#04140A" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="bk-floor" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#0B2D19"/><stop offset="1" stop-color="#020D06"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#bk-hall)"/>']
    # barrel vault ceiling with coffers
    for k in range(7):
        y = 40 + k * 26
        g.append(f'<path d="M{80 + k * 40} {y + 120}Q600 {y - 60 + k * 18} {1120 - k * 40} {y + 120}" fill="none" stroke="{INK}" stroke-opacity="{.10 + k * .03:.2f}"/>')
    for x in range(-6, 7):
        g.append(f'<path d="M{600 + x * 150} 40L{vx + x * 34} {vy - 120}" stroke="{INK}" stroke-opacity=".08"/>')
    # floor with perspective lines
    g.append(f'<path d="M0 {H}L330 470H870L1200 {H}Z" fill="url(#bk-floor)"/>')
    for x in range(-8, 9):
        g.append(f'<path d="M{600 + x * 34} 470L{600 + x * 150} {H}" stroke="{INK}" stroke-opacity=".08"/>')
    for k, y in enumerate((500, 540, 595, 665)):
        g.append(f'<path d="M{330 - (y - 470) * 1.32:.0f} {y}H{870 + (y - 470) * 1.32:.0f}" stroke="{INK}" stroke-opacity=".07"/>')
    # receding side colonnades
    for side in (-1, 1):
        for k in range(2):
            x = 600 + side * (560 - k * 52)
            top = 150 + k * 46
            bot = 690 - k * 50
            w = 34 - k * 4.5
            g.append(f'<rect x="{x - w / 2:.1f}" y="{top}" width="{w:.1f}" height="{bot - top}" fill="#0C321D" stroke="{INK}" stroke-opacity="{.5 - k * .07:.2f}"/>')
            g.append(f'<rect x="{x - w / 2 - 5:.1f}" y="{top - 8}" width="{w + 10:.1f}" height="8" fill="#0A2A17" stroke="{INK}" stroke-opacity="{.5 - k * .07:.2f}"/>')
    # light falling from the vault, and the medallion on the floor
    for x, w in ((470, 70), (600, 90), (730, 70)):
        g.append(f'<path d="M{x - w / 2} 40L{x + w / 2} 40L{x + w * 1.6} 700L{x - w * 1.6} 700Z" fill="{GOLD}" fill-opacity=".035"/>')
    for rx_, ry_, o in ((300, 58, .28), (220, 42, .22), (140, 27, .32), (60, 11, .5)):
        g.append(f'<ellipse cx="600" cy="590" rx="{rx_}" ry="{ry_}" fill="none" stroke="{GOLD}" stroke-opacity="{o}"/>')
    g.append(f'<path d="M588 584 600 596 612 584" fill="none" stroke="{GOLD}" stroke-opacity=".7" stroke-width="2"/>')
    # back wall with five rooms
    g.append(f'<rect x="300" y="190" width="600" height="280" fill="#04170B" stroke="{INK}" stroke-opacity=".3"/>')
    g.append(f'<path d="M300 190H900" stroke="{GOLD}" stroke-opacity=".5"/><text class="bk-wall" x="600" y="178" text-anchor="middle">{T("DISCIPLINE · EVIDENCE · TRUST")}</text>')
    rx = [348, 474, 600, 726, 852]
    for i, (key, t, short, body, facts, icon) in enumerate(ROOMS):
        x = rx[i]
        g.append(f'<g class="bk-room" data-room="{key}" tabindex="0" role="button" aria-label="{A(t)}"><path class="bk-ra" d="M{x - 48} 470V262A48 48 0 0 1 {x + 48} 262V470Z" fill="#04140A" stroke="{INK}" stroke-opacity=".55"/>'
                 f'<path class="bk-rg" d="M{x - 48} 470V262A48 48 0 0 1 {x + 48} 262V470Z" fill="url(#bk-room)"/><path d="M{x - 54} 470V262A54 54 0 0 1 {x + 54} 262V470" fill="none" stroke="{GOLD}" stroke-opacity=".35"/>'
                 f'<g transform="translate({x - 24} 300) scale(.75)" fill="none" stroke="{GOLD}" stroke-width="2">{icon}</g>'
                 f'<text class="bk-rt" x="{x}" y="392" text-anchor="middle">{T(t)}</text><text class="bk-rs" x="{x}" y="410" text-anchor="middle">{T(short)}</text>'
                 f'<circle class="bk-pin" cx="{x}" cy="440" r="7"/></g>')
    # side niches
    for key, x in (('oversight', 205), ('seed', 995)):
        n = next(n for n in NICHES if n[0] == key)
        g.append(f'<g class="bk-room bk-room--n" data-room="{key}" tabindex="0" role="button" aria-label="{A(n[1])}"><rect x="{x - 70}" y="300" width="140" height="170" rx="4" fill="#04140A" stroke="{INK}" stroke-opacity=".4"/>'
                 f'<path class="bk-rg" d="M{x - 70} 300h140v170h-140Z" fill="url(#bk-room)"/>')
        if key == 'oversight':
            for k in range(4):
                g.append(f'<rect x="{x - 50 + k * 28}" y="322" width="16" height="92" fill="#0C321D" stroke="{GOLD}" stroke-opacity=".7"/>')
        else:
            for k, h in enumerate((26, 44, 64, 88)):
                g.append(f'<rect x="{x - 48 + k * 26}" y="{414 - h}" width="18" height="{h}" fill="{GOLD}" fill-opacity="{.25 + k * .18:.2f}"/>')
        g.append(f'<text class="bk-rt" x="{x}" y="438" text-anchor="middle">{T(n[1])}</text><text class="bk-rs" x="{x}" y="456" text-anchor="middle">{T(n[2])}</text><circle class="bk-pin" cx="{x}" cy="290" r="7"/></g>')
    # link paths drawn by the 'how it connects' sequence
    pos = {k: (rx[i], 440) for i, k in enumerate(r[0] for r in ROOMS)}
    pos['oversight'] = (205, 470); pos['seed'] = (995, 470)
    g.append('<g class="bk-links">')
    for i, (a, b, _) in enumerate(LINKS):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        lift = 26 + abs(x2 - x1) * 0.16 + i * 6
        d = f'M{x1} {y1}C{x1} {y1 + lift} {x2} {y2 + lift} {x2} {y2}'
        g.append(f'<path class="bk-link" data-i="{i}" d="{d}" pathLength="1"/>')
    g.append('</g></svg>')
    return ''.join(g)


def build():
    data = {}
    for key, t, short, body, facts, _ in ROOMS + NICHES:
        data[key] = {'t': T(t), 's': T(short), 'b': T(body), 'f': [[T(a), T(b)] for a, b in facts]}
    ext = {k: {'t': T(t), 'b': T(b)} for k, t, b in EXT}
    links = [T(x) for _, _, x in LINKS]
    blob = html.escape(json.dumps({'rooms': data, 'ext': ext, 'links': links, 'final': T('Capital in. Discipline applied. Evidence out.')}, ensure_ascii=False), quote=True)
    return f"""<section id="capital" class="vx-sec vx-sec--bank">
<div class="vx-in">
<div class="bk-head">{eb('I\'ECO Capital', True)}<h2 class="vx-h2" style="color: #FFFFFF">{T('The fund that trades on VECTOR')}</h2>
<p class="vx-p vx-p--dark">{T('I\'ECO’s own investment fund, built the way institutional investors expect: independent valuation, independent audit, segregated custody and regular reporting. Step inside to see how every part fits together.')}</p></div>
<div class="bk" data-bank="{blob}">
<div class="bk-scene">
<div class="bk-layer bk-layer--ext">{exterior()}</div>
<div class="bk-layer bk-layer--int">{interior()}</div>
<div class="bk-hs"></div>
<div class="bk-card" hidden><button type="button" class="bk-x" aria-label="{A('Close')}">×</button><div class="bk-ck"></div><h3></h3><p></p><dl></dl></div>
<div class="bk-cap" aria-live="polite"></div>
</div>
<div class="bk-bar">
<button type="button" class="bk-btn bk-enter">{T('Enter the fund')}</button>
<button type="button" class="bk-btn bk-btn--line bk-connect" hidden>{T('Show how it connects')}</button>
<button type="button" class="bk-btn bk-btn--ghost bk-leave" hidden>{T('Step outside')}</button>
<span class="bk-hint">{T('Select any highlighted point to learn more.')}</span>
</div>
</div>
</div>
</section>"""
