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
assert '<em' not in hero and 'Transaction advisory · London' not in hero and '172px 32px 104px' in hero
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
     ['Capital arranged for financial institutions across emerging and frontier markets worldwide',
      'Mining and infrastructure mandates for clients worldwide',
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
pill_html = ''.join(f"""<li class="pl" data-i="{i}"><button type="button" class="pl-head" aria-expanded="{'true' if i == 0 else 'false'}" aria-controls="pl-body-{i}" id="pl-btn-{i}"><span class="pl-label" aria-hidden="true">{w}</span><span class="pl-word">{w}</span><span class="pl-plus" aria-hidden="true"></span></button><div class="pl-body" id="pl-body-{i}" role="region" aria-labelledby="pl-btn-{i}"><p class="pl-lead">{lead}</p><ul class="pl-points">{''.join(f'<li>{p}</li>' for p in pts)}</ul></div><span class="pl-progress" aria-hidden="true"></span></li>""" for i, (w, lead, pts) in enumerate(PILLARS))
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
SERVICES = [  # copy from the I'ECO Financial Advisory page (iecoholdings.com/financial-advisory)
    ('debt', 'Debt advisory', 'green', "Structuring smart debt capital for today's complex debt market.",
     'We advise clients on navigating the full spectrum of debt financing, from refinancing to structured credit, enabling access to optimal terms across diverse capital markets. Our role is to support businesses, private equity firms and shareholders in raising, retaining or restructuring capital efficiently.',
     ['Guarantee-backed financing', 'Receivables-based lending and discounting', 'Equipment and commodity flow financing', 'Acquisition and growth financing', 'Refinancing and debt restructuring', 'Recapitalisations and staple financing', 'Stress financing and liquidity solutions', 'Structured credit'],
     'We engage early in the financing process to craft tailored solutions and manage execution with precision, across sectors, ownership types and market conditions.'),
    ('strategic', 'Strategic finance', 'light', 'Long-term vision meets tactical execution.',
     'We help companies address the core financial issues shaping their future. From capital structure optimisation to scenario planning, we provide board-level strategic guidance rooted in data, market intelligence and decades of deal experience.',
     ['Capital structure optimisation', 'Scenario planning', 'Board-level strategic guidance', 'Guidance through transformation, uncertainty and opportunity'],
     'We focus on real-world, executable strategies that align with current capital markets and long-term business objectives.'),
    ('equity', 'Equity advisory', 'green', 'Unconflicted insight on equity capital markets.',
     "We advise companies and shareholders on equity transactions including IPOs, private placements, rights issues and hybrid financings. We operate independently of underwriting banks, allowing us to focus solely on our clients' long-term strategic and valuation goals.",
     ['Structuring and timing of equity issuances', 'Navigating public and private capital markets', 'Hybrid equity-debt solutions', 'Strategic alignment with long-term growth plans'],
     'Our team has deep experience in large-scale transactions across major global jurisdictions, ensuring the equity element of your capital strategy is well-positioned and value-accretive.'),
    ('ma', 'M&amp;A', 'light', 'Transaction leadership across the full M&amp;A lifecycle.',
     'We provide end-to-end M&amp;A advisory across buy-side, sell-side, joint ventures and public offers. Our team works across a broad range of industries and transaction sizes, always with a focus on value creation and deal certainty.',
     ['Mergers, acquisitions, divestitures and spin-offs', 'Cross-border transactions and complex deal structures', 'Defence strategies and shareholder value maximisation', 'Rule 3 advisory for UK Takeover Code compliance'],
     'Whether strategic or opportunistic, we support clients from deal sourcing through to closing with rigorous, independent guidance.'),
    ('restructuring', 'Restructuring &amp; special situations', 'green', 'Guiding stakeholders through complexity and change.',
     'Our Financial Restructuring Group advises companies, boards, lenders and investors through challenging and transitional situations. From distressed assets to complex capital structure adjustments, we deliver value-maximising solutions with discretion and clarity.',
     ['Capital structure redesign', 'Stakeholder negotiations', 'Turnaround strategy and liquidity planning', 'Distressed M&amp;A and asset optimisation'],
     'We work closely with sector teams and senior leadership, so every recommendation reflects both the numbers and the people behind them.'),
]
LINK = {'debt': 'debt advisory', 'strategic': 'strategic finance', 'equity': 'equity advisory', 'ma': 'M&amp;A', 'restructuring': 'restructuring'}
tabs = ''.join(f'<button type="button" class="sv-tab" role="tab" id="sv-tab-{k}" aria-controls="sv-panel-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"><span class="sv-tab-t">{t}</span><span class="sv-tab-bar" aria-hidden="true"></span></button>' for i, (k, t, *_r) in enumerate(SERVICES))
panels = ''.join(f"""<div class="sv-panel" role="tabpanel" id="sv-panel-{k}" aria-labelledby="sv-tab-{k}"{'' if i == 0 else ' hidden'}><div class="sv-tag">{tag}</div><h3 class="sv-t">{t}</h3><p class="sv-p">{d}</p><div class="sv-cols"><div class="sv-cover"><div class="sv-cover-k">What we cover</div><ul>{''.join(f'<li style="--i: {j}">{x}</li>' for j, x in enumerate(cov))}</ul></div><div class="sv-how"><div class="sv-cover-k">Our approach</div><p>{how}</p><a class="sv-a" href="financial-advisory.html#{k}">Explore {LINK[k]} →</a></div></div></div>""" for i, (k, t, th, tag, d, cov, how) in enumerate(SERVICES))
advisory = f"""<section id="advisory" class="solutions" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 48px">
<div style="display: flex; flex-wrap: wrap; gap: 20px 72px; align-items: flex-end; justify-content: space-between"><div style="display: flex; flex-direction: column; gap: 14px">{eyebrow('Financial advisory', '#0F6B45')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">Solutions for every business need</h2></div><p style="margin: 0; max-width: 520px; font-size: 18px; line-height: 1.65; color: #46544A">Independent financial advice across the capital structure, from bespoke debt solutions to equity raises and complex restructurings.</p></div>
<div class="sv">
<div class="sv-tabs" role="tablist" aria-label="Advisory services" aria-orientation="vertical">{tabs}</div>
<div class="sv-stage"><span class="sv-rings" aria-hidden="true"></span><span class="sv-sweep" aria-hidden="true"></span>{panels}</div>
</div>
</div>
</section>"""

# ============ 5. HOW WE WORK — centred rail, one panel per step (green) ============
HOW_IMG = 'https://aaaztuoofxpjszksaqhz.supabase.co/storage/v1/object/public/site/how/'
STEPS = [
    ('Introduction', 'Week 1', 'introduction', 'A tailored eligibility call with a senior adviser to understand your institution, your financing needs and your timing, before any commitment on either side.',
     ['Tailored eligibility call with a senior adviser', "Review of your institution's size, jurisdiction and financing objectives", 'Initial view on suitable instruments, from senior debt to trade finance', 'Scope, confidentiality and engagement terms agreed'], 'A clear view of fit and the agreed next steps'),
    ('Institutional profile', 'Weeks 1 to 3', 'profile', 'We prepare your institutional profile with you in the client portal, so lenders receive complete and consistent information from the start.',
     ['Profile pre-filled from public sources for your team to confirm', 'Financing request: amount, instrument, tenor and use of proceeds', 'Audited financial statements and supporting documents uploaded securely', 'Colleagues invited to the sections they own'], 'A lender-ready institutional profile'),
    ('Investor matching', 'Weeks 3 to 8', 'matching', 'Drawing on long-standing relationships with capital providers and institutional investors, we identify the most appropriate lenders and share your mandate under confidentiality.',
     ['Shortlist of lenders matched to your country, size and instrument', 'Confidential mandate summary; full information only under NDA', "Lender questions and information requests coordinated by I'ECO", 'Progress visible to your team in the client portal'], 'Indicative interest from qualified counterparties'),
    ('Terms to closing', 'Weeks 8 to 16', 'closing', 'We compare and negotiate terms on your behalf, independent of any lender, and manage due diligence and documentation through to signing.',
     ['Term sheets compared on pricing, tenor, covenants and security', "Negotiation led by I'ECO in your interest alone", 'Due diligence and documentation managed with your legal counsel', 'Conditions precedent tracked through to signing'], 'A signed facility agreement'),
    ('Disbursement &amp; monitoring', 'Weeks 16 to 32', 'disbursement', 'Funds are drawn down once conditions are met, and we stay alongside you for lender reporting and the next stage of your funding plan.',
     ['Conditions precedent satisfied and funds disbursed', 'Drawdown schedule and lender reporting set up', 'Covenant and reporting calendar monitored with your team', 'Groundwork laid for follow-on financing'], 'Capital deployed and a lasting lender relationship'),
]
nodes = ''.join(f'<button type="button" class="hw-node" role="tab" id="hw-tab-{i}" aria-controls="hw-panel-{i}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}"><span class="hw-dot" aria-hidden="true"></span><span class="hw-t">{t}</span><span class="hw-w">{w}</span></button>' for i, (t, w, *_r) in enumerate(STEPS))
hpanels = ''.join(f"""<div class="hw-panel" role="tabpanel" id="hw-panel-{i}" aria-labelledby="hw-tab-{i}"{'' if i == 0 else ' hidden'}><span class="hw-img" aria-hidden="true" style="background-image: url('{HOW_IMG}{img}.jpg')"></span><div class="hw-left"><div class="hw-step">{w}</div><h3 class="hw-pt">{t}</h3><p class="hw-pd">{d}</p><div class="hw-o"><span>Outcome</span>{o}</div></div><div class="hw-right"><div class="hw-k">What happens</div><ul class="hw-l">{''.join(f'<li>{x}</li>' for x in items)}</ul></div></div>""" for i, (t, w, img, d, items, o) in enumerate(STEPS))
how = f"""<section id="how" class="how" style="background: #001501; color: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 56px">
<div style="display: flex; flex-wrap: wrap; gap: 20px 72px; align-items: flex-end; justify-content: space-between"><div style="display: flex; flex-direction: column; gap: 14px">{eyebrow('How we work')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; letter-spacing: -0.01em">From first call to disbursement</h2></div><p style="margin: 0; max-width: 520px; font-size: 18px; line-height: 1.65; color: #C5D1C7">Five stages, one team. Select a stage to see what happens. Timings are indicative and every mandate is planned with you.</p></div>
<div class="hw">
<div class="hw-rail" role="tablist" aria-label="Stages of a mandate"><span class="hw-line" aria-hidden="true"><span class="hw-fill"></span></span>{nodes}</div>
<div class="hw-stage">{hpanels}</div>
</div>
</div>
</section>"""

# ============ 6. LATEST TRANSACTIONS — deal cards (white) ============
DEALS = [  # the five transactions published on iecoholdings.com/what-we-do
    ('Silk-way 2.0', 'uz', 'Uzbekistan', '$50.0M', 'Financial institution', 'Senior debt facility',
     'A senior debt facility structured and deployed for the same client as Silk-way, advancing its institutional growth strategy and regional market penetration.',
     'Follow-on mandate for a returning client'),
    ('Northstar', 'ca', 'Canada', '$75.0M', 'Mining', 'Debt &amp; equity',
     'Investment into a Canadian mining venture through a combination of debt and equity, supporting the development and expansion of resource assets.',
     'Long-term demand for critical minerals'),
    ('Bridge Point', 'tr', 'Turkey', '$80.0M', 'Financial institution', 'Strategic financial advisory',
     'A strategic financial advisory mandate for a Turkish financial institution, guiding complex financial structuring in a dynamic, evolving market.',
     'Supporting institutional growth'),
    ('Ivory Blue', 'ci', "Côte d'Ivoire", '$33.0M', 'Infrastructure', 'Debt',
     "Investment into a strategic infrastructure and debt opportunity, supporting essential assets in one of West Africa's fastest-growing economies.",
     'Stable, income-generating assets'),
    ('Silk-way', 'uz', 'Uzbekistan', '$20.0M', 'Financial institution', 'Debt investment',
     'A debt investment for a financial institution in Uzbekistan, supporting the expansion of essential financial services in a growing regional market.',
     'Strengthening institutional capacity'),
]
cards = ''.join(f"""<li class="dl" tabindex="0"><span class="dl-rings" aria-hidden="true"></span><div class="dl-top"><span class="dl-geo"><img src="assets/flags/{cc}.svg" alt="" width="22" height="16" loading="lazy">{country}</span><span class="dl-sector">{sector}</span></div><div class="dl-name">{name}</div><div class="dl-amt">{amt}</div><div class="dl-inst">{inst}</div><p class="dl-desc">{desc}</p><div class="dl-role"><span>{note}</span><span>I'ECO · Transaction advisory</span></div></li>""" for name, cc, country, amt, sector, inst, desc, note in DEALS)
SECTORS = [  # executed projects by sector, as published on iecoholdings.com/what-we-do
    ('78', 'Real estate', 'Residential, commercial and mixed-use assets'),
    ('47', 'Global commodities', 'Sourcing, logistics and strategic trading'),
    ('21', 'Infrastructure', 'Transport, energy, utilities and digital networks'),
    ('11', 'Energy', 'Oil, gas and renewables'),
    ('8', 'Financial institutions', 'Banks, asset managers and sovereign entities'),
    ('7', 'Mining', 'Critical minerals and metals'),
]
sectors = ''.join(f'<li class="sr"><span class="sr-n">{n}</span><span class="sr-t">{t}</span><span class="sr-d">{d}</span></li>' for n, t, d in SECTORS)
deals = f"""<section aria-label="Latest transaction advisory" class="deals" style="background: #FFFFFF">
<div style="max-width: 1200px; margin: 0 auto; padding: 128px 32px; display: flex; flex-direction: column; gap: 48px">
<div style="display: flex; flex-wrap: wrap; gap: 20px 72px; align-items: flex-end; justify-content: space-between"><div style="display: flex; flex-direction: column; gap: 14px">{eyebrow('Track record', '#0F6B45')}<h2 style="margin: 0; {SERIF}; font-size: 56px; line-height: 1.08; font-weight: 500; color: #001501; letter-spacing: -0.01em">Latest transaction advisory</h2></div><p class="deals-total">$258M <span>arranged across our five latest transactions</span></p></div>
<ul class="dls">{cards}</ul>
<div class="srs"><div class="srs-h"><span class="srs-n">172</span><span class="srs-t">executed projects across six sectors of focus</span></div><ul class="srs-l">{sectors}</ul></div>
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
