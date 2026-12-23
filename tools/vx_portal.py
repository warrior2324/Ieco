"""The client portal, recreated as a private-client app and shown through a guided tour."""
import math, random, html, json
from vx_common import T, A, eb, h2, TICK, CURSOR

UNITS, NAVU = 98412.367, 126.8325
VALUE = UNITS * NAVU            # 12,481,886.54


def nav_series():
    """252 daily values ending at VALUE, with realistic noise and a few drawdowns."""
    random.seed(21)
    n = 252
    v = [0.0]
    shocks = {60: -0.011, 61: -0.007, 140: -0.009, 141: -0.006, 142: 0.004, 200: -0.008}
    for i in range(1, n):
        r = 0.00036 + random.gauss(0, 0.0042) + shocks.get(i, 0)
        v.append(v[-1] + r)
    # the last month and the last quarter end higher, as on the statement
    for span, target in ((63, 0.041), (21, 0.0148)):
        k0 = n - span - 1
        need = target - (v[-1] - v[k0])
        for i in range(k0 + 1, n):
            v[i] += need * (i - k0) / span
    end = v[-1]
    start_val = VALUE / math.exp(end)
    return [start_val * math.exp(x) for x in v]


def chart(series, W=760, H=220, pad=8):
    lo, hi = min(series) * 0.995, max(series) * 1.003
    X = lambda i: pad + (W - 2 * pad) * i / (len(series) - 1)
    Y = lambda v: pad + (H - 2 * pad) * (hi - v) / (hi - lo)
    pts = ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(series))
    area = f'M{X(0):.1f},{H} L' + pts.replace(' ', ' L') + f' L{X(len(series) - 1):.1f},{H} Z'
    grid = ''.join(f'<path d="M0 {y:.1f}H{W}"/>' for y in (H * 0.25, H * 0.5, H * 0.75))
    return W, H, pts, area, grid, lo, hi


def build():
    s = nav_series()
    W, H, pts, area, grid, lo, hi = chart(s)
    ser_json = html.escape(json.dumps([round(x, 2) for x in s[::3]]), quote=True)
    mo_start = s[-21]
    mtd = VALUE - mo_start
    y1 = (VALUE / s[0] - 1) * 100
    sp = chart(s[-63:], 260, 70, 4)

    deals_ov = f"""<div class="pc-deal"><div><b>{T('USD 30m senior facility')}</b><span>{T('Commercial bank, West Africa · your participation USD 5m')}</span></div><div class="pc-stg"><i style="--w: 60%"></i></div><em>{T('Investor matching · 3 of 5')}</em></div>
<div class="pc-deal"><div><b>{T('USD 20m Tier 2 facility')}</b><span>{T('Financial institution, Central Asia · your participation USD 3m')}</span></div><div class="pc-stg"><i style="--w: 80%"></i></div><em>{T('Indicative terms · 4 of 5')}</em></div>
<div class="pc-deal pc-deal--new"><div><b>{T('USD 50m senior facility')}</b><span>{T('Leading commercial bank, West Africa')}</span></div><div class="pc-stg"><i style="--w: 12%"></i></div><em>{T('Tracking · added today')}</em></div>
<div class="pc-deal pc-deal--done"><div><b>{T('USD 10m trade finance line')}</b><span>{T('Commercial bank, West Africa · your participation USD 2m')}</span></div><div class="pc-stg"><i style="--w: 100%"></i></div><em>{T('Completed · repaying on schedule')}</em></div>"""
    tl = [('16 Dec', 'Lender Q&A call, senior facility', 'deal'), ('18 Dec', 'Information memorandum review due', 'you'), ('31 Dec', 'Monthly NAV statement', 'fund'), ('15 Jan', 'Q4 investor letter', 'fund'), ('Mid-Jan', 'Indicative terms expected', 'deal')]
    tl_html = ''.join(f'<li class="pc-t--{c}"><em>{T(a)}</em><span>{T(b)}</span></li>' for a, b, c in tl)
    news = [('Markets', 'US inflation cools to 2.7%; bond futures rally'), ('I\'ECO insight', 'Local-currency financing gains momentum in frontier markets'), ('Your fund', 'November statement published by the administrator')]
    news_html = ''.join(f'<li><em>{T(a)}</em>{T(b)}</li>' for a, b in news)

    overview = f"""<div class="pt-view on" data-v="overview">
<div class="pc-hero"><div><small>{T('Thursday 10 December · Strictly confidential')}</small><h4>{T('Good afternoon, Amara.')}</h4>
<div class="pc-val"><span>{T('Capital with I\'ECO Capital')}</span><b>${VALUE:,.2f}</b><em class="up">+${mtd:,.2f} {T('this month')} (+{mtd / mo_start * 100:.2f}%)</em></div></div>
<svg class="pc-spark" viewBox="0 0 260 70" preserveAspectRatio="none"><path d="{sp[3]}" fill="rgba(32,206,136,.16)"/><polyline points="{sp[2]}" fill="none" stroke="#20CE88" stroke-width="2"/></svg>
<div class="pc-rm"><span class="pc-av">SL</span><div><b>Sophie Laurent</b><em>{T('Your relationship manager')}</em></div><span class="pc-msgb" data-go="msgs">{T('Message')}</span></div></div>
<div class="pc-grid">
<div class="pc-card pc-c-deals"><div class="pc-k">{T('Deals in progress')}<em data-go="deals">{T('View all')}</em></div>{deals_ov}</div>
<div class="pc-card pc-c-wealth"><div class="pc-k">{T('Where your capital is invested')}</div><div class="pc-split"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="46" fill="none" stroke="#E4E9E3" stroke-width="16"/><circle cx="60" cy="60" r="46" fill="none" stroke="#0F6B45" stroke-width="16" pathLength="100" stroke-dasharray="86 100" transform="rotate(-90 60 60)"/><circle cx="60" cy="60" r="46" fill="none" stroke="#20CE88" stroke-width="16" pathLength="100" stroke-dasharray="14 100" stroke-dashoffset="-86" transform="rotate(-90 60 60)"/></svg>
<ul><li><i style="background: #0F6B45"></i>{T('Traditional markets')}<b>86%</b></li><li><i style="background: #20CE88"></i>{T('Non-traditional markets')}<b>14%</b></li><li class="pc-sub">{T('Cash at custodian')} <b>$1,247,310.08</b></li></ul></div></div>
<div class="pc-card pc-c-tl"><div class="pc-k">{T('Your timeline')}</div><ul class="pc-tl">{tl_html}</ul></div>
<div class="pc-card pc-c-news"><div class="pc-k">{T('News and insight')}</div><ul class="pc-news">{news_html}</ul></div>
<div class="pc-card pc-c-msg"><div class="pc-k">{T('Messages')}<em data-go="msgs">{T('Open')}</em></div><div class="pc-last"><span class="pc-av pc-av--s">SL</span><p>{T('Your November statement is ready. Three lenders are now reviewing the memorandum for the senior facility.')}</p></div></div>
</div></div>"""

    STG = [('Profile and documents', 'done', '12 Nov', ['KYC complete', 'Audited accounts received']),
           ('I\'ECO review', 'done', '26 Nov', ['Credit analysis', 'Profile approved']),
           ('Investor matching', 'now', 'Now', ['Memorandum shared under NDA', 'Lender Q&A on 16 Dec', 'Credit committees in January']),
           ('Indicative terms', '', 'Mid-Jan', ['Term sheets compared', 'Negotiation led by I\'ECO']),
           ('Closing', '', 'Feb', ['Documentation', 'Conditions precedent', 'First drawdown'])]
    steps = ''.join(f'<li class="{c}"><span class="pd-dot"></span><b>{T(a)}</b><em>{T(d)}</em><ul>{"".join(f"<li>{T(x)}</li>" for x in sub)}</ul></li>' for a, c, d, sub in STG)
    lenders = [('Development finance institution', 'Reviewing memorandum', 72), ('Trade finance fund', 'Questions submitted', 54), ('Regional commercial bank', 'Credit committee booked', 38)]
    deals = f"""<div class="pt-view" data-v="deals">
<div class="pd-list"><div class="pd-li on"><b>{T('USD 30m senior facility')}</b><span>{T('Investor matching')}</span></div><div class="pd-li"><b>{T('USD 20m Tier 2 facility')}</b><span>{T('Indicative terms')}</span></div><div class="pd-li pd-li--new"><b>{T('USD 50m senior facility')}</b><span>{T('Tracking')}</span></div><div class="pd-li pd-li--done"><b>{T('USD 10m trade finance line')}</b><span>{T('Completed · repaying on schedule')}</span></div></div>
<div class="pd-main">
<div class="pd-h"><div><small>{T('Senior unsecured facility · commercial bank, West Africa')}</small><h4>{T('USD 30m senior facility')}</h4></div><div class="pd-kv"><span>{T('Your participation')}<b>USD 5,000,000</b></span><span>{T('Tenor')}<b>{T('3 to 5 years')}</b></span><span>{T('Use of proceeds')}<b>{T('SME and trade lending')}</b></span></div></div>
<ol class="pd-steps">{steps}</ol>
<div class="pd-grid">
<div class="pd-card"><div class="pc-k">{T('Next steps')}</div><ul class="pd-next"><li class="you"><b>{T('You')}</b>{T('Review the information memorandum')}<em>{T('by 18 Dec')}</em></li><li><b>I\'ECO</b>{T('Host the lender Q&A call')}<em>16 Dec</em></li><li><b>I\'ECO</b>{T('Collect credit committee dates')}<em>{T('by 20 Dec')}</em></li></ul></div>
<div class="pd-card"><div class="pc-k">{T('Lender interest')}</div>{''.join(f'<div class="pd-ln"><span>{T(a)}</span><i style="--w: {p}%"></i><em>{T(b)}</em></div>' for a, b, p in lenders)}</div>
<div class="pd-card"><div class="pc-k">{T('Coming up')}</div><ul class="pd-up"><li><em>16 Dec</em>{T('Lender Q&A call')}</li><li><em>{T('Jan')}</em>{T('Credit committees')}</li><li><em>{T('Mid-Jan')}</em>{T('Indicative term sheets')}</li><li><em>{T('Feb')}</em>{T('Signing and first drawdown')}</li></ul></div>
</div>
<div class="pd-docs"><span class="pc-k">{T('Deal documents')}</span>{''.join(f'<span class="pd-doc"><i>PDF</i><b>{T(a)}</b><em>{T(b)}</em></span>' for a, b in [('Non-disclosure agreement', 'Signed 14 Nov'), ('Information memorandum', 'Version 2 · 2 Dec'), ('Lender Q&A log', 'Updated today'), ('Term sheet template', 'Draft')])}</div></div></div>"""

    sleeves = [('Traditional', 'Equity index futures', 31, '+1.92%', 'Long US and European indices as breadth improves'),
               ('Traditional', 'Government bond futures', 22, '+0.84%', 'Long duration as US inflation cools'),
               ('Traditional', 'Currencies', 15, '+0.41%', 'Long euro against the dollar as US rates fall'),
               ('Traditional', 'Energy and metals', 18, '+1.27%', 'Long crude and gold as supply tightens'),
               ('Non-traditional', 'Digital assets', 9, '+2.63%', 'Bitcoin and ether perpetuals, sized small'),
               ('Non-traditional', 'Event markets', 5, '+0.18%', 'Central bank outcomes, held to resolution')]
    rows = ''.join(f'<tr><td><span class="pw-tag pw-tag--{"t" if a == "Traditional" else "n"}">{T(a)}</span></td><td><b>{T(b)}</b></td><td>{c}%</td><td><i class="pw-bar" style="--w: {c * 3}%"></i></td><td class="up">{d}</td><td>{T(e)}</td></tr>' for a, b, c, d, e in sleeves)
    wealth = f"""<div class="pt-view" data-v="wealth">
<div class="pw-top"><span class="pw-vec" title="{A(T('Positions and values update from VECTOR, the platform I\'ECO Capital trades on'))}"><i></i>{T('VECTOR integration active')}</span><div><small>{T('Capital with I\'ECO Capital · valued by the independent administrator')}</small><b class="pw-val" data-val="{VALUE:.2f}">${VALUE:,.2f}</b><em class="up">+{y1:.2f}% {T('over 12 months')} · +${mtd:,.2f} {T('this month')}</em></div><div class="pw-rng"><span>1M</span><span>3M</span><span>YTD</span><span class="on">1Y</span></div></div>
<div class="pw-grid">
<div class="pw-chart" data-series="{ser_json}"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="none"><g class="pw-grid-l">{grid}</g><path class="pw-area" d="{area}"/><polyline class="pw-line" points="{pts}" pathLength="1"/><line class="pw-x" x1="0" x2="0" y1="0" y2="{H}"/><circle class="pw-c" r="5"/></svg><div class="pw-tip"></div><div class="pw-axis"><span>{T('Dec')}</span><span>{T('Mar')}</span><span>{T('Jun')}</span><span>{T('Sep')}</span><span>{T('Dec')}</span></div></div>
<div class="pw-brief"><div class="pc-k">{T('Daily brief')}</div><b class="up">+0.42% {T('today')}</b><ul><li><span>{T('Equity index futures')}</span><em class="up">+0.31%</em></li><li><span>{T('Bond futures')}</span><em class="up">+0.12%</em></li><li><span>{T('Currencies')}</span><em class="up">+0.04%</em></li><li><span>{T('Digital assets')}</span><em class="down">−0.05%</em></li></ul><p>{T('Cooler US inflation lifted equities and bonds together. The fund stayed within every limit.')}</p></div>
</div>
<table class="pw-tab"><thead><tr><th>{T('Market')}</th><th>{T('Sleeve')}</th><th>{T('Allocation')}</th><th></th><th>{T('This month')}</th><th>{T('Why it is held')}</th></tr></thead><tbody>{rows}</tbody></table>
<div class="pw-foot"><span>{T('Traditional')} <b>86%</b></span><span>{T('Non-traditional')} <b>14%</b></span><span>{T('Cash at custodian')} <b>$1,247,310.08</b></span><span>{T('Margin in use')} <b>13.6%</b></span><span>{T('Units held')} <b>{UNITS:,.3f}</b></span><span>{T('NAV per unit')} <b>{NAVU:,.4f}</b></span></div>
</div>"""

    cats = [('Statements', 14), ('Investor letters', 4), ('Risk reviews', 4), ('Tax and regulatory', 3), ('Fund documents', 6), ('Deal documents', 9)]
    docs = [('Capital account statement', 'November 2026', 'Statements', 'pdf'), ('Contract notes and trade confirmations', 'November 2026', 'Statements', 'pdf'),
            ('Quarterly investor letter', 'Q3 2026', 'Investor letters', 'pdf'), ('Risk and exposure review', 'Q3 2026', 'Risk reviews', 'pdf'),
            ('Audited financial statements', 'Year ended 2025', 'Fund documents', 'pdf'), ('Offering memorandum', 'Version 1.2', 'Fund documents', 'pdf'),
            ('Subscription agreement', 'Signed', 'Fund documents', 'pdf'), ('Annual tax report', '2025', 'Tax and regulatory', 'pdf'),
            ('Information memorandum', 'USD 30m senior facility', 'Deal documents', 'pdf')]
    opening, subs, gain, mfee, pfee = 12301214.73, 0.00, 216884.21, -15376.52, -20835.88
    closing = opening + subs + gain + mfee + pfee
    statement = f"""<div class="pdoc"><div class="pdoc-h"><div><b>I\'ECO Capital</b><span>{T('Capital account statement')}</span></div><div class="pdoc-r"><span>{T('Period')}</span><b>{T('1 to 30 November 2026')}</b></div></div>
<div class="pdoc-meta"><div><span>{T('Investor')}</span><b>Halden Family Office</b></div><div><span>{T('Account')}</span><b>IEC-00417</b></div><div><span>{T('Share class')}</span><b>{T('Founders, USD')}</b></div></div>
<table><tr><td>{T('Opening capital balance')}</td><td>{opening:,.2f}</td></tr><tr><td>{T('Subscriptions')}</td><td>{subs:,.2f}</td></tr><tr><td>{T('Net trading gains')}</td><td>{gain:,.2f}</td></tr><tr><td>{T('Management fee')}</td><td>({-mfee:,.2f})</td></tr><tr><td>{T('Performance fee accrual')}</td><td>({-pfee:,.2f})</td></tr><tr class="t"><td>{T('Closing capital balance')}</td><td>{closing:,.2f}</td></tr></table>
<div class="pdoc-u"><span>{T('Units held')} <b>{UNITS:,.3f}</b></span><span>{T('NAV per unit')} <b>{closing / UNITS:,.4f}</b></span></div>
<p>{T('Prepared by the independent administrator. Figures in US dollars.')}</p></div>"""
    documents = f"""<div class="pt-view" data-v="docs">
<div class="pdc-cats">{''.join(f'<span class="{"on" if i == 0 else ""}">{T(a)}<em>{b}</em></span>' for i, (a, b) in enumerate(cats))}</div>
<div class="pdc-grid"><ul class="pdc-list">{''.join(f'<li class="{"pdc-d1" if i == 0 else ""}"><i>PDF</i><div><b>{T(a)}</b><span>{T(b)} · {T(c)}</span></div><em>{T("New") if i < 2 else ""}</em></li>' for i, (a, b, c, d) in enumerate(docs))}</ul>
<div class="pdc-view"><div class="pdc-empty">{T('Select a document to open it here.')}</div>{statement}</div></div></div>"""

    chat = [('me', 'Hi Sophie. How is the senior facility progressing? And should I be concerned about the bond position after today’s CPI?', '14:18'),
            ('rm', 'Hi Amara. Three lenders are reviewing the memorandum, and we expect indicative terms in mid-January. On the fund, today’s CPI helped: the bond position gained on the day and remains within its limits.', '14:19'),
            ('me', 'Good to hear. Could we go through the lender feedback on Thursday?', '14:20'),
            ('rm', 'Of course. I have sent an invitation for Thursday at 15:00. Your November statement is in Documents.', '14:20')]
    msgs = f"""<div class="pt-view" data-v="msgs">
<div class="pm-wrap"><div class="pm-list"><div class="pm-li on"><span class="pc-av pc-av--s">SL</span><div><b>Sophie Laurent</b><span>{T('Relationship manager')}</span></div></div><div class="pm-li"><span class="pc-av pc-av--s pc-av--g">IC</span><div><b>{T('I\'ECO Capital')}</b><span>{T('Investor relations')}</span></div></div><div class="pm-li"><span class="pc-av pc-av--s pc-av--g">DT</span><div><b>{T('Deal team')}</b><span>{T('USD 30m senior facility')}</span></div></div></div>
<div class="pm-thread"><div class="pm-h"><span class="pc-av pc-av--s">SL</span><div><b>Sophie Laurent</b><em><i></i>{T('Online')}</em></div></div>
<div class="pm-body">{''.join(f'<div class="pm-m pm-m--{w}" data-i="{i}"><p data-text="{A(t)}"></p><em>{tm}</em></div>' for i, (w, t, tm) in enumerate(chat))}<div class="pm-typing"><i></i><i></i><i></i></div></div>
<div class="pm-in"><span class="pm-field"></span><span class="pm-send">{T('Send')}</span></div></div></div></div>"""

    opp = f"""<div class="po-note"><span class="po-ic">!</span><div><b>{T('New opportunity')}</b><span>{T('I\'ECO has advised on a USD 50m senior facility for a leading commercial bank in West Africa.')}</span></div><span class="po-view">{T('View')}</span></div>
<div class="po-modal"><div class="po-card"><div class="po-h"><small>{T('Opportunity · strictly confidential')}</small><h4>{T('USD 50m senior facility')}</h4><span>{T('Leading commercial bank, West Africa')}</span></div>
<p>{T('I\'ECO has been mandated to arrange a senior unsecured facility for a leading commercial bank with a strong SME franchise. Proceeds will fund SME and trade lending. Participations are open to qualified lenders.')}</p>
<dl><div><dt>{T('Instrument')}</dt><dd>{T('Senior unsecured term loan')}</dd></div><div><dt>{T('Size')}</dt><dd>USD 50,000,000</dd></div><div><dt>{T('Tenor')}</dt><dd>{T('3 years')}</dd></div><div><dt>{T('Minimum participation')}</dt><dd>USD 5,000,000</dd></div><div><dt>{T('Rating')}</dt><dd>B (Fitch)</dd></div><div><dt>{T('Commitments by')}</dt><dd>{T('30 January')}</dd></div></dl>
<div class="po-act"><span class="po-save">{T('Save')}</span><span class="po-int">{T('I’m interested')}</span></div></div></div>"""

    app = f"""<div class="pt-app" aria-hidden="true">
<div class="pt-top"><span class="pt-brand">I\'ECO<small>{T('Private client')}</small></span>
<nav class="pt-nav-h"><span class="pt-nav on" data-v="overview">{T('Overview')}</span><span class="pt-nav" data-v="deals">{T('Deals')}</span><span class="pt-nav" data-v="wealth">{T('Wealth')}</span><span class="pt-nav" data-v="docs">{T('Documents')}</span><span class="pt-nav" data-v="msgs">{T('Messages')}</span></nav>
<span class="pt-icons"><svg viewBox="0 0 16 16"><circle cx="7" cy="7" r="5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="m11 11 3.5 3.5" stroke="currentColor" stroke-width="1.4"/></svg><span class="pt-bell"><svg viewBox="0 0 16 16"><path d="M8 2a4 4 0 0 1 4 4v3l1.5 2.5h-11L4 9V6a4 4 0 0 1 4-4ZM6.5 13.5a1.5 1.5 0 0 0 3 0" fill="none" stroke="currentColor" stroke-width="1.3"/></svg><i>1</i></span></span>
<span class="pt-user"><span class="pc-av pc-av--s pc-av--w">AO</span><span><b>Amara Okafor</b><em>Halden Family Office</em></span></span></div>
<div class="pt-main">{overview}{deals}{wealth}{documents}{msgs}</div>
{opp}
<div class="vp-toast">{TICK}<span class="pt-toast-t">{T('Added to your deals. We will keep you updated.')}</span></div>
{CURSOR}
</div>"""

    CH = [('Overview', 'Everything in one view: the value of the client’s capital, deals in progress, where the money is invested, what is coming up, news and messages.'),
          ('New opportunity', 'When I\'ECO advises on a new transaction, qualified clients are told first. One click saves it; one more registers interest and adds it to their deals.'),
          ('Deals', 'Each deal, stage by stage: what is done, what is happening now, what comes next, who has to act and how lenders are responding.'),
          ('Wealth', 'The client’s capital as it moves: twelve months of daily values, the split between traditional and non-traditional markets, each holding and why it is held.'),
          ('Documents', 'Statements, contract notes, investor letters, risk reviews, audited accounts, tax reports, fund and deal documents. Each one opens in place.'),
          ('Messages', 'A named relationship manager, one message away. Questions about positions or deals are answered in the same place as the work.')]
    caps = html.escape('|'.join(T(b) for _, b in CH), quote=True)
    months = [T(x) for x in ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')]
    tracks = [('Monthly', 'Capital account statement and NAV, from the independent administrator', 'm', list(range(12))),
              ('Quarterly', 'Investor letter with performance attribution, risk review and market outlook', 'q', [0, 3, 6, 9]),
              ('Annually', 'Audited financial statements for the prior year', 'a', [3])]
    grid = ''.join(f'<div class="ry-row"><div class="ry-l"><i class="ry-{c}"></i><b>{T(a)}</b><span>{T(b)}</span></div><div class="ry-cells">{"".join(f"<span class=\"{"on" if k in ks else ""}\" style=\"--k: {k}\"></span>" for k in range(12))}</div></div>' for a, b, c, ks in tracks)
    ry = f"""<div class="ry vx-reveal"><div class="ry-head"><h3>{T('A year of reporting')}</h3><p>{T('Investors don’t need a live screen to trust their capital. They need independent, regular and clear reporting, and one place to find it.')}</p></div>
<div class="ry-grid"><div class="ry-row ry-row--m"><div class="ry-l"></div><div class="ry-cells">{''.join(f'<span>{m}</span>' for m in months)}</div></div>{grid}
</div>
<p class="ry-note">{T('Statements and letters are issued after each period closes; audited accounts follow the financial year end.')}</p></div>"""
    return f"""<section id="reporting" class="vx-sec" style="background: #001501; color: #FFFFFF">
<div class="vx-in">
<div class="vx-head">{eb('The client portal', True)}{h2('Everything a client needs, in one place', True)}<p class="vx-p vx-p--dark">{T('The portal is where clients follow their deals step by step, watch how their capital is invested and performing, open every statement and document, and speak to their relationship manager. It is VECTOR’s evidence, made visible.')}</p></div>
<div class="tour tour--pt" data-tour="pt">
<div class="tour-bar"><span class="tour-title">{T('Guided tour')}</span><button type="button" class="tour-play" aria-label="{A('Pause the tour')}"><span></span></button></div>
<div class="tour-stage"><div class="tour-scale">{app}</div></div>
<ol class="tour-ch tour-ch--6">{''.join(f'<li><button type="button" data-ch="{i}"><span class="tour-n">{i + 1}</span><span class="tour-l">{T(a)}</span><i></i></button></li>' for i, (a, _) in enumerate(CH))}</ol>
<p class="tour-cap" aria-live="polite" data-caps="{caps}">{T(CH[0][1])}</p>
</div>
{ry}
<p class="vx-note vx-note--dark">{T('The portal tour is an illustrative recreation. Names, figures and documents are examples, not client data or results.')}</p>
</div>
</section>"""
