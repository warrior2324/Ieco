"""Homepage revision 2 (2 Dec 2026). Rebuilds the <template> sections of index.html.
Content is drawn from the site's own published copy (what-we-do, financial-advisory)."""
import re, sys
PATH = sys.argv[1]; ORIGINAL = sys.argv[2]   # current index.html, and the pre-revision original (for the hero)
s = open(PATH, encoding='utf-8').read()
orig = open(ORIGINAL, encoding='utf-8').read()

def template_sections(doc):
    t0 = doc.index('<template id="page-template">'); t1 = doc.index('</template>', t0); tpl = doc[t0:t1]
    first = tpl.index('<section id="top"'); last = tpl.rindex('</section>') + len('</section>')
    secs = re.findall(r'<section[\s\S]*?</section>', tpl[first:last]); by = {}
    for x in secs:
        tag = x[:x.index('>') + 1]
        m = re.search(r'\bid="([^"]+)"', tag) or re.search(r'aria-label="([^"]+)"', tag); by[m.group(1)] = x
    return t0, t1, tpl, first, last, by

t0, t1, tpl, first, last, by = template_sections(s)
_, _, _, _, _, oby = template_sections(orig)

SERIF = "font-family: 'Cormorant Garamond', Georgia, serif"
def eyebrow(text, color='#20CE88', rule=True):
    r = f'<div style="width: 72px; height: 1px; background: {color}"></div>' if rule else ''
    return f'{r}<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: {color}; font-weight: 600">{text}</div>'

# ============ 1. HERO — as on the Russian page, upright, strip restored with one sourced line each ============
hero = oby['top']
hero = hero.replace('<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88">Transaction advisory · London</div>\n', '')
hero = hero.replace('I\'ECO, where purposes intersect with <em style="font-style: italic">opportunities</em></h1>', 'I\'ECO, where purposes intersect with opportunities</h1>')
hero = hero.replace('padding: 220px 32px 120px; display: flex; flex-wrap: wrap; gap: 56px 72px', 'padding: 172px 32px 104px; display: flex; flex-wrap: wrap; gap: 44px 72px')
assert '<em' not in hero and 'Transaction advisory · London' not in hero and '136px 32px 104px' in hero
LINES = {
    'Our core line of work': 'Debt, capital structuring and advisory for banks, asset managers and sovereign entities.',
    'Local insight, global expertise': 'Unlocking value in regions often overlooked by traditional capital.',
    'One team throughout': 'Eligibility, institutional profile, investor matching and closing, under one mandate.',
}
for cap, line in LINES.items():
    hero = hero.replace(f'<div style="font-size: 15px; color: #C5D1C7">{cap}</div>',
                        f'<div style="font-size: 15px; color: #C5D1C7">{cap}</div><div class="strip-line">{line}</div>')
assert hero.count('strip-line') == 3

# ============ 2. OUR PRINCIPLES — three interactive pillars (white) ============
PILLARS = [
    ('Experience', 'Command of global and regional market dynamics, with skills and insight specific to the markets our clients operate in.',
     ['Capital arranged for financial institutions in Uzbekistan and Turkey',
      'Mining and infrastructure mandates in Canada and Côte d\'Ivoire',
      'Advisory across debt, equity, M&A and restructuring']),
    ('Integrity', 'We ask tough questions, listen well and act solely in our clients\' interest, with every mandate handled in strict confidence.',
     ['Mandates shared with lenders only under confidentiality',
      'Independent of underwriting banks',
      'Incorporated in England and AMLS-registered']),
    ('Rationality', 'We are fact-driven and action-oriented. A well-organised, risk-averse approach to financial management guides every recommendation.',
     ['Structures aligned with current capital markets',
      'Risk assessed before capital is committed',
      'Recommendations built to withstand a credit committee']),
]
pill_html = ''.join(f"""<li class="pl" data-i="{i}"><button type="button" class="pl-head" aria-expanded="{'true' if i == 0 else 'false'}" aria-controls="pl-body-{i}" id="pl-btn-{i}"><span class="pl-word-wrap"><span class="pl-word">{w}</span></span><span class="pl-plus" aria-hidden="true"></span></button><div class="pl-body" id="pl-body-{i}" role="region" aria-labelledby="pl-btn-{i}"><p class="pl-lead">{lead}</p><ul class="pl-points">{''.join(f'<li>{p}</li>' for p in pts)}</ul></div><span class="pl-progress" aria-hidden="true"></span></li>""" for i, (w, lead, pts) in enumerate(PILLARS))
principles = f"""<section aria-label="Our principles" class="principles" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 56px">
<div style="display: flex; flex-wrap: wrap; gap: 20px 72px; align-items: flex-end; justify-content: space-between"><div style="display: flex; flex-direction: column; gap: 14px">{eyebrow('Our principles', '#0F6B45')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">Three principles,<br>applied to every mandate</h2></div><p style="margin: 0; max-width: 520px; font-size: 18px; line-height: 1.65; color: #46544A">We live in a complex environment, filled with uncertainties and continuous changes. We embrace these challenges.</p></div>
<ol class="pillars">{pill_html}</ol>
</div>
</section>"""

# ============ 3. WHO WE WORK WITH — green section, click-to-highlight boxes ============
who = f"""<section aria-label="Who we work with" class="who" style="background: #001501; color: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 48px">
<div style="display: flex; flex-direction: column; gap: 14px; max-width: 720px">{eyebrow('Who we work with')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; letter-spacing: -0.01em">Two sides of every transaction</h2></div>
<div class="duo">
<article id="banks" class="duo-box is-on" tabindex="0" aria-current="true">
<div class="duo-k">For banks &amp; financial institutions</div>
<h3 class="duo-t">Raise funding without running the process yourself</h3>
<p class="duo-p">We collaborate with banks, asset managers and sovereign entities to strengthen financial ecosystems through strategic advisory, capital structuring and institutional partnerships.</p>
<ul class="duo-l">
<li>Senior loans, subordinated debt, trade finance lines and guarantee facilities</li>
<li>Structured credit, guarantee-backed and receivables-based financing</li>
<li>One institutional profile, completed once in the client portal</li>
<li>Every step of the mandate visible to your team</li>
</ul>
<a class="duo-a" href="#check">See if your institution qualifies →</a>
</article>
<article id="investors" class="duo-box" tabindex="0" aria-current="false">
<div class="duo-k">For lenders &amp; investors</div>
<h3 class="duo-t">Pre-screened mandates, ready to assess</h3>
<p class="duo-p">We identify the most appropriate lenders for each mandate and share it under confidentiality, so you review only opportunities that fit your criteria.</p>
<ul class="duo-l">
<li>Confidential mandate summaries by country, size and instrument</li>
<li>Financial institutions, mining, infrastructure, energy, real estate and commodities</li>
<li>Full information under confidentiality</li>
<li>Indicative interest submitted online</li>
</ul>
<a class="duo-a" href="connect.html">Register as a lender →</a>
</article>
</div>
</div>
</section>"""

# ============ 4. SOLUTIONS — service explorer (white) ============
SERVICES = [
    ('debt', 'Debt advisory', 'We advise on the full spectrum of debt financing, from refinancing to structured credit, enabling access to optimal terms across diverse capital markets.',
     ['Refinancing and debt restructuring', 'Structured credit', 'Guarantee-backed financing', 'Receivables-based lending and discounting', 'Equipment and commodity flow financing', 'Acquisition and growth financing']),
    ('strategic', 'Strategic finance', 'Long-term vision meets tactical execution: executable strategies aligned with current capital markets and long-term business objectives.',
     ['Capital structure optimisation', 'Scenario planning', 'Board-level strategic guidance', 'Guidance through transformation, uncertainty and opportunity']),
    ('equity', 'Equity advisory', 'Advice on IPOs, private placements, rights issues and hybrid financings, independent of underwriting banks and focused on long-term valuation.',
     ['Structuring and timing of equity issuances', 'Navigating public and private capital markets', 'Hybrid equity-debt solutions', 'Strategic alignment with long-term growth plans']),
    ('ma', 'M&A', 'End-to-end advisory across buy-side, sell-side, joint ventures and public offers, from deal sourcing through to closing.',
     ['Mergers, acquisitions, divestitures and spin-offs', 'Cross-border transactions and complex deal structures', 'Defence strategies and shareholder value maximisation', 'Rule 3 advisory for UK Takeover Code compliance']),
    ('restructuring', 'Restructuring & special situations', 'Guidance for companies, boards, lenders and investors through challenging and transitional situations, with discretion and clarity.',
     ['Capital structure redesign', 'Stakeholder negotiations', 'Turnaround strategy and liquidity planning', 'Distressed M&A and asset optimisation']),
]
tabs = ''.join(f'<button type="button" class="sv-tab" role="tab" id="sv-tab-{k}" aria-controls="sv-panel-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"><span class="sv-tab-t">{t}</span><span class="sv-tab-bar" aria-hidden="true"></span></button>' for i, (k, t, *_r) in enumerate(SERVICES))
panels = ''.join(f"""<div class="sv-panel{' is-on' if i == 0 else ''}" role="tabpanel" id="sv-panel-{k}" aria-labelledby="sv-tab-{k}"{'' if i == 0 else ' hidden'}><h3 class="sv-t">{t}</h3><p class="sv-p">{d}</p><div class="sv-cover"><div class="sv-cover-k">What we cover</div><ul>{''.join(f'<li>{x}</li>' for x in cov)}</ul></div><a class="sv-a" href="financial-advisory.html#{k}">Explore {t.split(' &')[0].lower() if t != 'M&A' else 'M&amp;A'} →</a></div>""" for i, (k, t, d, cov) in enumerate(SERVICES))
advisory = f"""<section id="advisory" class="solutions" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 48px">
<div style="display: flex; flex-wrap: wrap; gap: 20px 72px; align-items: flex-end; justify-content: space-between"><div style="display: flex; flex-direction: column; gap: 14px">{eyebrow('Financial advisory', '#0F6B45')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">Solutions for every business need</h2></div><p style="margin: 0; max-width: 520px; font-size: 18px; line-height: 1.65; color: #46544A">Independent financial advice across the capital structure, from bespoke debt solutions to equity raises and complex restructurings.</p></div>
<div class="sv">
<div class="sv-tabs" role="tablist" aria-label="Advisory services" aria-orientation="vertical">{tabs}</div>
<div class="sv-stage">{panels}</div>
</div>
</div>
</section>"""
advisory = advisory.replace('Explore restructuring →', 'Explore restructuring →').replace('Explore debt advisory →', 'Explore debt advisory →')

# ============ 5. HOW WE WORK — centred rail, one panel per step (green) ============
STEPS = [
    ('Introduction', 'Week 1', 'An initial conversation to understand your institution, your financing needs and your timing.',
     ['One-minute eligibility check online', 'Introductory call with your relationship manager', 'Scope and engagement terms agreed'], 'A clear view of fit and next steps'),
    ('Institutional profile', 'Weeks 1–3', 'Confirm pre-filled information, add your financing request and provide documents in the client portal.',
     ['Profile pre-filled for you to confirm', 'Financing request and audited financial statements', 'Colleagues invited to the sections they own'], 'A lender-ready institutional profile'),
    ('Investor matching', 'Weeks 3–8', 'We identify the most appropriate lenders and share your mandate under confidentiality.',
     ['Shortlist of suitable lenders and investors', 'Confidential mandate summary and NDAs', 'Lender questions coordinated by I\'ECO'], 'Indicative interest from qualified counterparties'),
    ('Terms to closing', 'Weeks 8–16', 'Indicative terms, documentation and disbursement, with one team throughout.',
     ['Term sheets compared and negotiated', 'Due diligence and documentation', 'Conditions precedent, signing and disbursement'], 'Funds disbursed'),
]
nodes = ''.join(f'<button type="button" class="hw-node" role="tab" id="hw-tab-{i}" aria-controls="hw-panel-{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"><span class="hw-dot" aria-hidden="true"></span><span class="hw-t">{t}</span><span class="hw-w">{w}</span></button>' for i, (t, w, *_r) in enumerate(STEPS))
hpanels = ''.join(f"""<div class="hw-panel{' is-on' if i == 0 else ''}" role="tabpanel" id="hw-panel-{i}" aria-labelledby="hw-tab-{i}"{'' if i == 0 else ' hidden'}><div class="hw-left"><div class="hw-step">{w}</div><h3 class="hw-pt">{t}</h3><p class="hw-pd">{d}</p></div><div class="hw-right"><div class="hw-k">What happens</div><ul class="hw-l">{''.join(f'<li>{x}</li>' for x in items)}</ul><div class="hw-o"><span>Outcome</span>{o}</div></div></div>""" for i, (t, w, d, items, o) in enumerate(STEPS))
how = f"""<section id="how" class="how" style="background: #001501; color: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 56px">
<div style="display: flex; flex-direction: column; align-items: center; text-align: center; gap: 14px; max-width: 720px; margin: 0 auto"><div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88; font-weight: 600">How we work</div><h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; letter-spacing: -0.01em">From first call to disbursement</h2><p style="margin: 0; font-size: 17px; line-height: 1.6; color: #C5D1C7">Four stages, one team. Select a stage to see what happens. Timings are indicative and every mandate is planned with you.</p></div>
<div class="hw">
<div class="hw-rail" role="tablist" aria-label="Stages of a mandate"><span class="hw-line" aria-hidden="true"><span class="hw-fill"></span></span>{nodes}</div>
<div class="hw-stage">{hpanels}</div>
</div>
</div>
</section>"""

# ============ 6. LATEST TRANSACTIONS — deal cards (white) ============
DEALS = [
    ('SW', 'Silk-way 2.0', 'uz', 'Uzbekistan', '$50.0M', 'Financial institution', 'Senior debt facility'),
    ('BP', 'Bridge Point', 'tr', 'Turkey', '$80.0M', 'Financial institution', 'Strategic financial advisory mandate'),
    ('SW', 'Silk-way', 'uz', 'Uzbekistan', '$20.0M', 'Financial institution', 'Debt investment'),
    ('NS', 'Northstar', 'ca', 'Canada', '$75.0M', 'Mining', 'Debt and equity investment'),
    ('IB', 'Ivory Blue', 'ci', "Côte d'Ivoire", '$33.0M', 'Infrastructure', 'Debt investment'),
]
cards = ''.join(f"""<li class="dl"><div class="dl-top"><span class="dl-mono" aria-hidden="true">{m}</span><span class="dl-geo"><img src="assets/flags/{cc}.svg" alt="" width="20" height="15" loading="lazy">{country}</span></div><div class="dl-name">{name}</div><div class="dl-amt">{amt}</div><div class="dl-sector">{sector}</div><p class="dl-desc">{desc}</p><div class="dl-role">I'ECO · Transaction advisory</div></li>""" for m, name, cc, country, amt, sector, desc in DEALS)
deals = f"""<section aria-label="Latest transaction advisory" class="deals" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 48px">
<div style="display: flex; flex-wrap: wrap; gap: 20px 72px; align-items: flex-end; justify-content: space-between"><div style="display: flex; flex-direction: column; gap: 14px">{eyebrow('Track record', '#0F6B45')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">Latest transaction advisory</h2></div><p class="deals-total">$258M <span>arranged across five transactions</span></p></div>
<ul class="dls">{cards}</ul>
</div>
</section>"""

# ============ 7. ELIGIBILITY CHECK — now on green ============
check = by['check']
check = check.replace('<section id="check" class="check" style="background: #F4F6F3">', '<section id="check" class="check" style="background: #001501; color: #FFFFFF">')
check = check.replace('<div style="width: 72px; height: 1px; background: #0F6B45"></div>\n<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #0F6B45; font-weight: 600">Eligibility check · two minutes</div>',
                      '<div style="width: 72px; height: 1px; background: #20CE88"></div>\n<div style="font-size: 14px; letter-spacing: 3px; text-transform: uppercase; color: #20CE88; font-weight: 600">Eligibility check · two minutes</div>')
check = check.replace("font-weight: 500; color: #001501; letter-spacing: -0.01em\">Can we help your institution?</h2>", "font-weight: 500; color: #FFFFFF; letter-spacing: -0.01em\">Can we help your institution?</h2>")
check = check.replace('<p style="margin: 0; font-size: 17px; line-height: 1.6; color: #46544A">Share a few details', '<p style="margin: 0; font-size: 17px; line-height: 1.6; color: #C5D1C7">Share a few details')
check = check.replace('padding: 144px 32px; display: flex; flex-wrap: wrap; gap: 48px; align-items: flex-start', 'padding: 128px 32px; display: flex; flex-wrap: wrap; gap: 48px; align-items: flex-start')
assert 'color: #FFFFFF; letter-spacing: -0.01em">Can we help' in check and '#C5D1C7">Share' in check

# ============ 8. INSIGHTS (white, unchanged) · 9. CONNECT joins the footer (green) ============
insight = by['insight'].replace('padding: 144px 32px', 'padding: 128px 32px', 1)
connect = by['connect']
connect = connect.replace('<section id="connect" style="background: #F4F6F3">', '<section id="connect" class="closing" style="background: #001501; color: #FFFFFF">')
connect = connect.replace('font-weight: 500; color: #001501; letter-spacing: -0.01em">Engage with I\'ECO</h2>', 'font-weight: 500; color: #FFFFFF; letter-spacing: -0.01em">Engage with I\'ECO</h2>')
connect = connect.replace('<p style="margin: 0; font-size: 17px; color: #46544A; line-height: 1.6">An introductory call', '<p style="margin: 0; font-size: 17px; color: #C5D1C7; line-height: 1.6">An introductory call')
connect = connect.replace('min-height: 58px; padding: 0 36px; background: #001501; color: #FFFFFF; text-decoration: none', 'min-height: 58px; padding: 0 36px; background: #FFFFFF; color: #001501; text-decoration: none')
connect = connect.replace('min-height: 58px; padding: 0 36px; border: 1px solid #001501; color: #001501; text-decoration: none', 'min-height: 58px; padding: 0 36px; border: 1px solid #FFFFFF; color: #FFFFFF; text-decoration: none')
connect = connect.replace('padding: 120px 32px; display: flex; flex-wrap: wrap; gap: 32px; align-items: center', 'padding: 112px 32px 96px; display: flex; flex-wrap: wrap; gap: 32px; align-items: center')
assert 'class="closing"' in connect and 'color: #FFFFFF; letter-spacing: -0.01em">Engage' in connect and 'background: #FFFFFF; color: #001501' in connect

order = [hero, principles, who, advisory, how, deals, check, insight, connect]
tpl_new = tpl[:first] + '\n\n'.join(order) + tpl[last:]
s = s[:t0] + tpl_new + s[t1:]

# render-only component: drop the list data that is now plain HTML
c0 = s.index('class Component extends DCLogic {'); c1 = s.index('DC.mount(Component);')
comp = s[c0:c1]
comp = re.sub(r"deals: \[[\s\S]*?\],\n", "", comp, count=1)
comp = re.sub(r"services: \[[\s\S]*?\],\n", "", comp, count=1)
assert 'deals:' not in comp and 'services:' not in comp and 'posts:' in comp
s = s[:c0] + comp + s[c1:]
open(PATH, 'w', encoding='utf-8').write(s)
print('revision 2 built')
