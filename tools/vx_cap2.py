"""I'ECO Capital, 14 Dec: the two desks drawn as two matching see-through buildings, and the team drawn as a tree."""
from vx_common import T, A


def _building(title, sub, floors, gap, label):
    """One building: clear floor plates on four columns, one floor per market, its name and contracts beside it."""
    ax, ay, az, w, d, ox, top = 10.0, 2.7, 8.0, 8.0, 8.0, 92.0, 84.0
    n = len(floors)

    def Q(x, y, i, z=0.0):
        return (ox + (x - y) * ax, top + i * gap + (x + y) * ay - z * az)

    def P(pts):
        return ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts)

    def block(x, y, i, dx, dy, dz):
        tp = [Q(x, y, i, dz), Q(x + dx, y, i, dz), Q(x + dx, y + dy, i, dz), Q(x, y + dy, i, dz)]
        lf = [Q(x, y + dy, i, dz), Q(x + dx, y + dy, i, dz), Q(x + dx, y + dy, i), Q(x, y + dy, i)]
        rf = [Q(x + dx, y, i, dz), Q(x + dx, y + dy, i, dz), Q(x + dx, y + dy, i), Q(x + dx, y, i)]
        return f'<polygon class="mb-bl" points="{P(lf)}"/><polygon class="mb-br" points="{P(rf)}"/><polygon class="mb-bt" points="{P(tp)}"/>'

    spots = [(1.6, 1.8), (4.6, 1.2), (2.6, 4.0), (4.8, 3.6), (1.4, 4.6)]
    cols_back = ''.join(f'<path class="mb-col" d="M{Q(cx, cy, 0)[0]:.1f} {Q(cx, cy, 0)[1]:.1f}V{Q(cx, cy, n - 1)[1]:.1f}"/>' for cx, cy in ((0, 0),))
    cols_front = ''.join(f'<path class="mb-col" d="M{Q(cx, cy, 0)[0]:.1f} {Q(cx, cy, 0)[1]:.1f}V{Q(cx, cy, n - 1)[1]:.1f}"/>' for cx, cy in ((w, 0), (0, d), (w, d)))
    levels = ''
    for i, (name, contracts) in enumerate(floors):
        c = [Q(0, 0, i), Q(w, 0, i), Q(w, d, i), Q(0, d, i)]
        l, fr, r = c[3], c[2], c[1]
        edge = f'M{l[0]:.1f} {l[1]:.1f}L{fr[0]:.1f} {fr[1]:.1f}L{r[0]:.1f} {r[1]:.1f}v4L{fr[0]:.1f} {fr[1] + 4:.1f}L{l[0]:.1f} {l[1] + 4:.1f}Z'
        bx, by = spots[i % len(spots)]
        levels += (f'<g class="mb-l" style="--k: {n - 1 - i}"><path class="mb-e" d="{edge}"/><polygon class="mb-p" points="{P(c)}"/>'
                   f'{block(bx, by, i, 2.2, 1.6, 1.3)}{block(bx + 2.7, by + 0.4, i, 1.1, 1.1, 0.8)}'
                   f'<path class="mb-ld" d="M{r[0] + 5:.1f} {r[1]:.1f}H{r[0] + 22:.1f}"/>'
                   f'<text class="mb-n" x="{r[0] + 30:.1f}" y="{r[1] - 1:.1f}">{T(name)}</text>'
                   f'<text class="mb-s" x="{r[0] + 30:.1f}" y="{r[1] + 16:.1f}">{T(contracts)}</text></g>')
    base = Q(w, d, n - 1)[1]
    ground = f'<path class="mb-g" d="M4 {base + 16:.1f}H428"/>'
    return (f'<svg class="mb-svg" viewBox="0 0 432 {base + 30:.0f}" role="img" aria-label="{A(label)}">'
            f'<text class="mb-h" x="12" y="28">{T(title)}</text><text class="mb-hs" x="12" y="48">{T(sub)}</text>'
            f'{cols_back}{levels}{cols_front}{ground}</svg>')


def buildings():
    fut = _building('Futures desk', 'CME micro futures', [
        ('Equity indices', 'Micro E-mini index futures'),
        ('Interest rates', 'Micro Treasury yield futures'),
        ('Currencies', 'Micro FX futures'),
        ('Energy', 'Micro WTI crude oil futures'),
        ('Metals', 'Micro gold, silver and copper'),
    ], 60.0, 'The futures desk drawn as a building with five clear floors, one for each market group')
    dig = _building('Digital assets desk', 'CME micro cryptocurrency futures', [
        ('Bitcoin', 'Micro Bitcoin futures (MBT)'),
        ('Ether', 'Micro Ether futures (MET)'),
        ('Solana', 'Micro SOL futures (MSL)'),
    ], 120.0, 'The digital assets desk drawn as a matching building with three clear floors: Bitcoin, Ether and Solana')
    cap_f = T('Five market groups, one floor each. Micro contracts are a fraction of the standard contract size, so every position can be sized precisely to its risk limit.')
    cap_d = T('Bitcoin, Ether and Solana, traded as regulated, cash-settled futures listed on CME. The desk runs on the same research, the same risk limits and the same journal as the futures desk.')
    return (f'<div class="mb-pair"><figure class="mb">{fut}<figcaption>{cap_f}</figcaption></figure>'
            f'<figure class="mb">{dig}<figcaption>{cap_d}</figcaption></figure></div>'
            f'<p class="mb-foot">{T("Two desks, each capitalised and reported separately, under one set of risk limits enforced by VECTOR.")}</p>')


TEAM = [('Trading', ['Futures markets', 'Digital asset markets']),
        ('Quantitative research', ['Systematic models', 'Risk measurement']),
        ('Economics', ['Macro and policy analysis', 'Emerging markets']),
        ('Finance', ['Capital structuring', 'Institutional advisory']),
        ('Technology', ['The VECTOR platform', 'Data and security'])]
TEAM_LABEL = 'The team drawn as a tree: I\'ECO Capital at the top, branching into trading, quantitative research, economics, finance and technology'


def _tree_down():
    """Wide screens: the root on top, five disciplines in a row, what each covers underneath."""
    W, bw, n = 960, 172, len(TEAM)
    step = (W - bw) / (n - 1)
    rcx, ry, rh = W / 2, 8, 64
    by = 150
    out = ''
    for i, (b, leaves) in enumerate(TEAM):
        cx = bw / 2 + i * step
        out += (f'<g class="tt-b" style="--k: {i}"><path class="tt-w" d="M{rcx:.1f} {ry + rh}C{rcx:.1f} {ry + rh + 46} {cx:.1f} {by - 46} {cx:.1f} {by}"/>'
                f'<rect class="tt-bx" x="{cx - bw / 2:.1f}" y="{by}" width="{bw}" height="38" rx="3"/><text class="tt-bt" x="{cx:.1f}" y="{by + 24}" text-anchor="middle">{T(b)}</text>'
                f'<path class="tt-w tt-w--l" d="M{cx - bw / 2 + 12:.1f} {by + 38}V{by + 96}"/>')
        for j, lf in enumerate(leaves):
            ly = by + 66 + j * 30
            out += (f'<path class="tt-w tt-w--l" d="M{cx - bw / 2 + 12:.1f} {ly}h10"/><circle class="tt-d" cx="{cx - bw / 2 + 25:.1f}" cy="{ly}" r="3"/>'
                    f'<text class="tt-l" x="{cx - bw / 2 + 35:.1f}" y="{ly + 4.5}">{T(lf)}</text>')
        out += '</g>'
    return (f'<svg class="wv tt tt--d" viewBox="0 0 {W} 262" role="img" aria-label="{A(TEAM_LABEL)}">{out}'
            f'<rect class="tt-root" x="{rcx - 70}" y="{ry}" width="140" height="{rh}" rx="3"/>'
            f'<text class="tt-rt" x="{rcx}" y="{ry + 32}" text-anchor="middle">I\'ECO</text><text class="tt-rs" x="{rcx}" y="{ry + 50}" text-anchor="middle">Capital</text></svg>')


def _tree_side():
    """Phones: the same tree as a nested list, so the words stay full size."""
    items = ''.join(f'<li><b>{T(b)}</b><ul>{"".join(f"<li>{T(x)}</li>" for x in leaves)}</ul></li>' for b, leaves in TEAM)
    return f'<div class="tt-m" role="img" aria-label="{A(TEAM_LABEL)}"><div class="tt-m-root">I\'ECO <span>Capital</span></div><ul class="tt-m-l">{items}</ul></div>'


def team_tree():
    return _tree_down() + _tree_side()
